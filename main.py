import pygame
import sys
import time
import random
import os
from game.engine import EduMarioEngine
from game.learning_manager import LearningManager
from ai.agent import AIAgent
from ui.overlay import GameOverlay

# Initialiser Pygame et le mixer AVANT la boucle principale
pygame.init()
pygame.mixer.init() # Initialiser le mixer pour la musique

# --- Fonction Auxiliaire Audio (Utilisant Sound) ---
def play_audio_if_available(challenge_or_lesson):
    if challenge_or_lesson and 'audio_ref' in challenge_or_lesson:
        audio_path = challenge_or_lesson.get('audio_ref')
        if audio_path and os.path.exists(audio_path):
            try:
                if pygame.mixer.music.get_busy(): pygame.mixer.music.stop()
                print(f"[Audio] Tentative Sound: {audio_path}")
                sound = pygame.mixer.Sound(audio_path)
                sound.play()
                print(f"[Audio] Lecture Sound OK.")
                return True
            except pygame.error as e:
                print(f"ERREUR pygame.mixer.Sound: {e}")
                return False
        else: print(f"[Audio] Fichier non trouvé: {audio_path}")
    return False
# ---------------------------------------------------

def main():
    # Initialiser les composants
    engine = EduMarioEngine()
    ai_agent = AIAgent()
    learning_manager = LearningManager(ai_agent)
    
    # Initialiser Pygame et créer une fenêtre
    screen_width, screen_height = 640, 480
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("EduMario Japonais - Logique Séquentielle")
    
    # Créer l'overlay
    overlay = GameOverlay(screen_width, screen_height)
    
    # --- Variables d'état du JEU MARIO --- 
    game_state = "playing"  # "playing", "challenge", "lesson", "reward"
    clock = pygame.time.Clock()
    prev_info = {}

    # --- Variables d'état et contenu de l'APPRENTISSAGE (Définitions groupées) --- 
    current_learning_step = 0
    current_activity = None
    current_reward = None
    # --- Séquence d'Apprentissage Linéaire --- 
    # Définir CLAIREMENT chaque étape, y compris prononciation et traduction
    learning_sequence = [
        # 6 Alphabets (Apprendre + Prononcer)
        {'type': 'learn_kana', 'kana': 'あ'}, 
        {'type': 'pronounce_kana', 'kana': 'あ'}, 
        {'type': 'learn_kana', 'kana': 'い'}, 
        {'type': 'pronounce_kana', 'kana': 'い'},
        {'type': 'learn_kana', 'kana': 'う'}, 
        {'type': 'pronounce_kana', 'kana': 'う'},
        {'type': 'learn_kana', 'kana': 'え'}, 
        {'type': 'pronounce_kana', 'kana': 'え'},
        {'type': 'learn_kana', 'kana': 'お'}, 
        {'type': 'pronounce_kana', 'kana': 'お'},
        {'type': 'learn_kana', 'kana': 'か'}, 
        {'type': 'pronounce_kana', 'kana': 'か'},
        # 6 Mots (Apprendre/Construire + Prononcer + Traduire)
        {'type': 'learn_word', 'word': 'あう', 'kana': ['あ', 'う']}, # Apprendre
        {'type': 'pronounce_word', 'word': 'あう'}, # Prononcer
        {'type': 'translate_word_challenge', 'word': 'あう', 'correct_translation': 'rencontrer'}, # Traduire
        {'type': 'learn_word', 'word': 'うえ', 'kana': ['う', 'え']},
        {'type': 'pronounce_word', 'word': 'うえ'},
        {'type': 'translate_word_challenge', 'word': 'うえ', 'correct_translation': 'dessus'},
        # ... (Ajouter les 4 autres mots avec leurs 3 étapes chacun)
        # ...
        # 6 Phrases (Apprendre/Construire + Prononcer)
        {'type': 'learn_phrase', 'phrase': 'いえ の うえ', 'words': ['いえ', 'うえ']},
        {'type': 'pronounce_phrase', 'phrase': 'いえ の うえ'}, # Nouveau type à gérer
        # ... (Ajouter les 5 autres phrases avec leurs 2 étapes chacune)
        # ...
        # Récompense Finale
        {'type': 'final_reward', 'song_title': 'Chanson Niveau 1'} 
    ]
    max_steps = len(learning_sequence)
    # -------------------------------------------------------

    # Reset the environment
    state = engine.reset()
    print(f"Début Apprentissage - Étape {current_learning_step}/{max_steps}")
    
    # Game loop
    running = True
    while running:
        # Gestion des événements
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                # --- Validation Espace (pour leçons simples) --- 
                elif event.key == pygame.K_SPACE and game_state in ["lesson", "challenge"]:
                    if current_activity and current_activity.get('type') in ['lesson_info', 'lesson_audio', 'challenge_info']:
                        print(f"[VALIDATION] Étape {current_learning_step} validée par Espace.")
                        current_learning_step += 1 # AVANCER À L'ÉTAPE SUIVANTE
                        if current_learning_step >= max_steps:
                            print("[LEVEL END] Séquence terminée -> Reward")
                            current_reward = { 'type': 'song', 'content': { 'title': f'Chanson Fin', 'file': 'resources/song1.mp3' } }
                            game_state = "reward"
                        else:
                            print(f"[PROGRESS] Passage à l'étape {current_learning_step}. Retour au jeu.")
                            game_state = "playing"
                        current_activity = None
                    else:
                        print(f"[DEBUG] K_SPACE ignoré (état={game_state}, type={current_activity.get('type') if current_activity else 'None'})")
                # --- Rejouer Audio (Touche R) --- 
                elif event.key == pygame.K_r and game_state == "lesson":
                     if current_activity and 'audio_ref' in current_activity:
                         print(f"[DEBUG] K_R - Replaying audio")
                         play_audio_if_available(current_activity)
                # --- Validation Récompense --- 
                elif game_state == "reward" and event.key == pygame.K_SPACE:
                    if current_reward and current_reward['type'] == 'song':
                        try:
                            song_path = current_reward['content']['file']
                            if os.path.exists(song_path):
                                # Utiliser Music pour la chanson
                                pygame.mixer.music.load(song_path)
                                pygame.mixer.music.play()
                                print(f"Lecture chanson: {song_path}")
                            else:
                                print(f"ERREUR: Fichier chanson introuvable: {song_path}")
                        except pygame.error as e:
                            print(f"ERREUR Mixer: Impossible de lire la chanson - {e}")
                        except KeyError:
                            print("ERREUR: Informations manquantes pour la chanson dans current_reward")
                    print("Fin de la démo du niveau 1.")
                    running = False 

            # --- Gestion Clic Souris QCM ---    
            elif event.type == pygame.MOUSEBUTTONDOWN and game_state == "challenge":
                 if current_activity and current_activity.get('type') == 'challenge_qcm':
                    mouse_pos = pygame.mouse.get_pos()
                    options_rects = current_activity.get('_option_rects', {})
                    clicked_key = None
                    for key, rect in options_rects.items():
                        if rect.collidepoint(mouse_pos): clicked_key = key; break
                    if clicked_key:
                        is_correct = learning_manager.check_qcm_answer(current_activity, clicked_key)
                        if is_correct:
                            print(f"[VALIDATION] QCM Correct ({clicked_key})! Étape {current_learning_step} validée.")
                            current_learning_step += 1 # AVANCER À L'ÉTAPE SUIVANTE
                            if current_learning_step >= max_steps:
                                print("[LEVEL END] Séquence terminée -> Reward")
                                current_reward = { 'type': 'song', 'content': { 'title': f'Chanson Fin', 'file': 'resources/song1.mp3' } }
                                game_state = "reward"
                            else:
                                print(f"[PROGRESS] Passage à l'étape {current_learning_step}. Retour au jeu.")
                                game_state = "playing"
                            current_activity = None
                        else: print(f"[INFO] QCM Incorrect ({clicked_key}). Réessayez.")
        
        # --- Mettre à jour le jeu MARIO --- 
        if game_state == "playing":
            # Obtenir l'action du joueur (code existant)
            keys = pygame.key.get_pressed()
            action = 0 # NOOP par défaut
            if keys[pygame.K_RIGHT]: 
                action = 1  # Droite
            elif keys[pygame.K_LEFT]: 
                action = 2  # Gauche
            elif keys[pygame.K_DOWN]: 
                action = 3  # Bas
            elif keys[pygame.K_UP]: 
                action = 4  # Haut
            elif keys[pygame.K_a]: 
                action = 5  # A (saut)
            elif keys[pygame.K_s]: 
                action = 6  # B (vitesse/tir)
            
            # Effectuer l'action
            state, reward, done, info = engine.step(action)
            
            # Détecter des événements MARIO
            mario_events = engine.detect_events(prev_info, info)
            prev_info = info.copy()
            
            # --- Déclencher l'APPRENTISSAGE --- 
            # Condition 1: Le joueur a-t-il effectué une action (autre que NOOP)?
            # player_action_taken = (action != 0) # Retiré, car trop sensible
            # Condition 2: Un événement SPÉCIFIQUE s'est-il produit?
            specific_event_occurred = any(ev in ['high_jump', 'got_coin'] for ev in mario_events)
            
            # Déclencher UNIQUEMENT si un événement spécifique a eu lieu
            should_trigger_learning = specific_event_occurred

            # Ajouter la condition game_state == "playing"
            if game_state == "playing" and should_trigger_learning and current_learning_step < max_steps:
                print(f"[TRIGGER] Apprentissage déclenché par ÉVÉNEMENT! Events: {mario_events}. État: {game_state}. Préparation Étape {current_learning_step}...")
                step_data = learning_sequence[current_learning_step]
                print(f"[DEBUG] Données Étape: {step_data}")
                
                # --- APPEL AU LEARNING MANAGER --- 
                # On passe SEULEMENT step_data maintenant
                current_activity = learning_manager.prepare_learning_activity(step_data)
                print(f"[DEBUG] Activité préparée: {current_activity}") 
                activity_type_prepared = current_activity.get('type')
                
                # --- Déterminer nouvel état --- 
                if activity_type_prepared == 'error':
                     print(f"[ERROR] Erreur préparation Étape {current_learning_step}. Passage auto.")
                     current_learning_step += 1 # Sauter l'étape en erreur
                     if current_learning_step >= max_steps: game_state = "reward"
                     else: game_state = "playing"
                     current_activity = None 
                elif activity_type_prepared in ['lesson_info', 'lesson_audio']:
                     print(f"[STATE] -> Lesson")
                     game_state = "lesson"
                     if activity_type_prepared == 'lesson_audio':
                         play_audio_if_available(current_activity)
                elif activity_type_prepared in ['challenge_qcm', 'challenge_info']:
                     print(f"[STATE] -> Challenge")
                     game_state = "challenge"
                else:
                     print(f"[WARN] Type préparé inconnu ({activity_type_prepared}). -> Playing")
                     game_state = "playing"
                     current_activity = None
                # L'étape est maintenant prête, on attend la validation du joueur
            
            # --- Gestion fin de niveau MARIO (Drapeau / Mort) --- 
            if done:
                if info.get('flag_get', False):
                    print("Drapeau Mario atteint!")
                    # Que faire ? Continuer l'apprentissage ou juste récompense Mario ?
                    # Pour l'instant, on ne fait rien de spécial, la progression éducative prime.
                    pass
                else:
                    # Partie perdue, réinitialiser Mario mais PAS l'apprentissage
                    print("Mort de Mario. Réinitialisation du niveau Mario.")
                    state = engine.reset()
                    # On continue à la même étape d'apprentissage
        
        # --- Affichage (vérifier l'ordre et ajouter log) --- 
        # 1. Afficher le jeu Mario
        game_frame = engine.render()
        if game_frame is None: pass 
        game_surface = pygame.surfarray.make_surface(game_frame.transpose(1, 0, 2))
        if game_surface.get_width() != screen_width or game_surface.get_height() != screen_height:
            game_surface = pygame.transform.scale(game_surface, (screen_width, screen_height))
        screen.blit(game_surface, (0, 0))
        
        # 2. Afficher les notifications (optionnel)
        notification_layer = overlay.draw_notifications()
        screen.blit(notification_layer, (0, 0))

        # 3. Afficher l'overlay activité/récompense (DESSINÉ EN DERNIER)
        overlay_surface = None # Réinitialiser
        if game_state in ["challenge", "lesson"] and current_activity:
            overlay_surface = overlay.show_activity(current_activity) 
        elif game_state == "reward" and current_reward:
            overlay_surface = overlay.show_reward(current_reward['type'], current_reward['content'])
        
        if overlay_surface: # Si un overlay a été généré
             screen.blit(overlay_surface, (0, 0))
        
        # DEBUG: Log final avant flip
        print(f"[DISPLAY DEBUG] End of frame. Game State: {game_state}. Is Overlay Active: {overlay_surface is not None}")
        
        # Mettre à jour TOUT l'affichage
        pygame.display.flip()
        clock.tick(60)
    
    # Nettoyer
    engine.close()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()