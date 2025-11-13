# ui/overlay.py
import pygame
import sys
import time

# Essayer d'importer une police supportant le japonais
def get_japanese_font(size):
    # Noms de polices courants supportant le japonais
    font_names = ['Meiryo', 'MS Gothic', 'Yu Gothic', 'TakaoPGothic', 'Noto Sans CJK JP', 'Arial Unicode MS']
    for name in font_names:
        try:
            return pygame.font.SysFont(name, size)
        except:
            continue
    print("WARN: Aucune police japonaise trouvée, utilisation de la police système par défaut.")
    return pygame.font.SysFont(None, size) # Fallback

class GameOverlay:
    def __init__(self, screen_width, screen_height):
        pygame.init()
        self.screen_width = screen_width
        self.screen_height = screen_height
        # Utiliser la fonction pour obtenir les polices
        self.font = get_japanese_font(36)
        self.small_font = get_japanese_font(24)
        self.large_font = get_japanese_font(48) 
        self.kana_font = get_japanese_font(60) # Police plus grande pour les Kana
        
        # Surfaces d'overlay
        self.overlay_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        self.notification_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        
        # Pour afficher le mot collecté temporairement
        self.last_collected_word = None
        self.word_display_timer = 0
        self.word_display_duration = 2 # secondes
    
    def show_activity(self, activity_data):
        """Afficher une leçon ou un défi basé sur activity_data"""
        self.overlay_surface.fill((0, 0, 0, 0))
        pygame.draw.rect(self.overlay_surface, (0, 0, 0, 180), 
                         (50, 50, self.screen_width - 100, self.screen_height - 100))
        
        activity_type = activity_data.get('type', 'error')
        title = activity_data.get('title', 'Activité')
        
        # Afficher le titre
        title_text = self.font.render(title, True, (255, 255, 255))
        self.overlay_surface.blit(title_text, (100, 70))
        
        y_pos = 130 # Position verticale initiale pour le contenu

        # --- Affichage spécifique par type d'activité ---
        if activity_type == 'lesson_info':
            # Afficher le contenu textuel
            content = activity_data.get('content', '')
            # Gérer les retours à la ligne potentiels
            lines = content.split('\n')
            for line in lines:
                text = self.font.render(line, True, (255, 255, 255))
                self.overlay_surface.blit(text, (100, y_pos))
                y_pos += 40
            instruction = "Appuyez sur ESPACE pour continuer"

        elif activity_type == 'lesson_audio':
            # Afficher l'aide textuelle à la prononciation
            hint = activity_data.get('pronunciation_hint', '(Prononciation ici)')
            kana_or_word = title.split(':')[1].strip() # Extrait le kana/mot du titre
            
            # Afficher le kana/mot en grand
            display_text = self.kana_font.render(kana_or_word, True, (255, 255, 0))
            text_rect = display_text.get_rect(center=(self.screen_width // 2, y_pos + 40))
            self.overlay_surface.blit(display_text, text_rect)
            y_pos += 100

            hint_text = self.font.render(f"Prononciation: {hint}", True, (255, 255, 255))
            self.overlay_surface.blit(hint_text, (100, y_pos))
            y_pos += 50
            # TODO: Ajouter un bouton ou une indication pour jouer l'audio si implémenté
            instruction = "Appuyez sur ESPACE pour continuer"

        elif activity_type == 'challenge_qcm':
            question = activity_data.get('question', 'Question ?')
            options = activity_data.get('options', {}) # Doit être un dict { 'A': '...', ...}
            
            question_text = self.font.render(question, True, (255, 255, 255))
            self.overlay_surface.blit(question_text, (100, y_pos))
            y_pos += 60

            # Afficher les options cliquables
            option_rects = {} # Stocker les rects pour la détection de clic
            for key in sorted(options.keys()): # Assure l'ordre A, B, C
                option_str = f"{key}) {options[key]}"
                option_surf = self.font.render(option_str, True, (255, 255, 255))
                rect = pygame.Rect(100, y_pos, self.screen_width - 200, 50)
                pygame.draw.rect(self.overlay_surface, (50, 50, 150, 200), rect, border_radius=5)
                self.overlay_surface.blit(option_surf, (120, y_pos + 10))
                option_rects[key] = rect # Associer la clé ('A', 'B', 'C') au rect
                y_pos += 70
                
            activity_data['_option_rects'] = option_rects # Stocker les rects dans les données
            instruction = "Cliquez sur la bonne réponse"

        elif activity_type == 'challenge_info' or activity_type == 'error':
             # Pour les défis non interactifs ou les erreurs
            content = activity_data.get('content', 'Information')
            lines = content.split('\n')
            for line in lines:
                text = self.font.render(line, True, (255, 255, 255))
                self.overlay_surface.blit(text, (100, y_pos))
                y_pos += 40
            instruction = "Appuyez sur ESPACE pour continuer"
            
        else:
            # Type inconnu
            text = self.font.render(f"Type d'activité non supporté: {activity_type}", True, (255, 0, 0))
            self.overlay_surface.blit(text, (100, y_pos))
            instruction = "Appuyez sur ESPACE pour continuer (erreur)"
        
        # Afficher les instructions générales en bas
        instruction_text = self.small_font.render(instruction, True, (255, 255, 255))
        instr_rect = instruction_text.get_rect(center=(self.screen_width // 2, self.screen_height - 80))
        self.overlay_surface.blit(instruction_text, instr_rect)
        
        return self.overlay_surface
    
    def show_reward(self, reward_type, content):
        """Afficher une récompense (ex: chanson japonaise)"""
        # Effacer l'overlay
        self.overlay_surface.fill((0, 0, 0, 0))
        
        # Dessiner un fond semi-transparent
        pygame.draw.rect(self.overlay_surface, (0, 0, 0, 180), 
                         (50, 50, self.screen_width - 100, self.screen_height - 100))
        
        # Titre
        title = "Récompense débloquée!"
        title_text = self.large_font.render(title, True, (255, 215, 0))  # Gold color
        self.overlay_surface.blit(title_text, (100, 100))
        
        # Description
        if reward_type == 'song':
            description = f"Vous avez débloqué une chanson: {content.get('title', 'Inconnue')}"
        else:
            description = "Vous avez débloqué une nouvelle récompense!"
            
        desc_text = self.font.render(description, True, (255, 255, 255))
        self.overlay_surface.blit(desc_text, (100, 160))
        
        # Instructions
        instruction = "Appuyez sur ESPACE pour écouter" if reward_type == 'song' else "Appuyez sur ESPACE pour continuer"
        instruction_text = self.small_font.render(instruction, True, (255, 255, 255))
        self.overlay_surface.blit(instruction_text, (100, self.screen_height - 100))
        
        return self.overlay_surface

    def show_collected_word(self, word):
        """Met à jour le mot à afficher et réinitialise le timer"""
        self.last_collected_word = word
        self.word_display_timer = time.time() # Temps actuel

    def draw_notifications(self):
        """Dessine les notifications temporaires comme le mot collecté"""
        self.notification_surface.fill((0, 0, 0, 0)) # Effacer la surface de notification
        
        if self.last_collected_word and time.time() < self.word_display_timer + self.word_display_duration:
            # Afficher le mot au centre en haut
            word_text = self.large_font.render(f"Trigger: {self.last_collected_word}", True, (255, 255, 0)) # Jaune
            text_rect = word_text.get_rect(center=(self.screen_width // 2, 50))
            self.notification_surface.blit(word_text, text_rect)
        else:
            self.last_collected_word = None # Arrêter d'afficher
            
        return self.notification_surface