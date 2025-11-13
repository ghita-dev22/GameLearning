import gym_super_mario_bros
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT
from nes_py.wrappers import JoypadSpace

class EduMarioEngine:
    def __init__(self):
        # Initialiser l'environnement Mario
        self.env = gym_super_mario_bros.make('SuperMarioBros-v0')
        self.env = JoypadSpace(self.env, SIMPLE_MOVEMENT)
        
        # État du jeu
        self.current_state = None
        self.current_score = 0
        self.collected_words = []
        self.unlocked_levels = [1]
        self.current_level = 1
        
    def reset(self):
        """Réinitialiser l'environnement"""
        self.current_state = self.env.reset()
        return self.current_state
    
    def step(self, action):
        """Effectuer une action dans l'environnement"""
        self.current_state, reward, done, info = self.env.step(action)
        return self.current_state, reward, done, info
    
    def render(self):
        """Afficher l'état actuel du jeu"""
        return self.env.render(mode='rgb_array')
    
    def close(self):
        """Fermer l'environnement"""
        self.env.close()
    
    def detect_events(self, prev_info, current_info):
        """Détecter des événements spécifiques et significatifs."""
        events = []

        # --- LOGGING DÉTAILLÉ ---
        y_pos_prev = prev_info.get('y_pos', 0)
        y_pos_curr = current_info.get('y_pos', 0)
        y_diff = y_pos_prev - y_pos_curr # Positif = saut vers le haut

        coins_prev = prev_info.get('coins', 0)
        coins_curr = current_info.get('coins', 0)
        coins_diff = coins_curr - coins_prev

        # Afficher les différences uniquement si elles sont non nulles
        if y_diff != 0 or coins_diff != 0:
             print(f"[DETECT EVENT LOG] y_diff: {y_diff}, coins_diff: {coins_diff}")
        # --- FIN LOGGING ---
        
        # 1. Grand Saut ? (Seuil encore réduit)
        # Vérifier une DIMINUTION significative de y_pos (saut vers le HAUT)
        if y_diff > 5: # Seuil réduit à 5
             print(f"[DETECT EVENT LOG] High Jump detected! (y_diff: {y_diff})") # Log spécifique
             events.append('high_jump') 
            
        # 2. A pris une pièce ?
        if coins_diff > 0:
            print(f"[DETECT EVENT LOG] Got Coin detected! (coins_diff: {coins_diff})") # Log spécifique
            events.append('got_coin')
            
        # Retrait de 'moved' et 'jumped' (trop sensibles)
            
        return list(set(events))