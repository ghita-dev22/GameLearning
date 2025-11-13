import random
from ai.agent import AIAgent
from gtts import gTTS 
import os 

# Définir le dossier cache audio
AUDIO_CACHE_DIR = "audio_cache"
if not os.path.exists(AUDIO_CACHE_DIR):
    try:
        os.makedirs(AUDIO_CACHE_DIR)
    except OSError as e:
        print(f"ERREUR: Impossible de créer le dossier {AUDIO_CACHE_DIR}: {e}")
        # Optionnel: définir un chemin de fallback ou arrêter
        AUDIO_CACHE_DIR = "." # Utiliser le dossier courant comme fallback

# Modification de la classe LearningManager pour intégrer votre AIAgent

class LearningManager:
    def __init__(self, ai_agent: AIAgent):
        self.ai_agent = ai_agent
        # On pourrait charger ici des données statiques si nécessaire

    def _synthesize_audio(self, text, lang='ja'):
        """
        Utilise gTTS pour générer un fichier MP3 pour le texte donné.
        Retourne le chemin du fichier audio généré ou None en cas d'erreur.
        """
        try:
            # Nettoyer le texte pour le nom de fichier
            safe_filename = "".join(c for c in text if c.isalnum() or c in ('_', '-')).rstrip()
            if not safe_filename:
                safe_filename = f"audio_{random.randint(1000,9999)}"
            
            filepath = os.path.join(AUDIO_CACHE_DIR, f"{safe_filename}.mp3")
            
            # Ne générer que si le fichier n'existe pas déjà
            if not os.path.exists(filepath):
                print(f"[gTTS] Génération audio pour: {text} -> {filepath}")
                tts = gTTS(text=text, lang=lang, slow=False)
                tts.save(filepath)
            else:
                print(f"[gTTS] Utilisation du cache audio: {filepath}")
            return filepath
        except Exception as e:
            print(f"ERREUR gTTS: Impossible de synthétiser l'audio pour '{text}' - {e}")
            return None

    def prepare_learning_activity(self, step_data: dict):
        """
        Prépare les données pour une activité d'apprentissage (leçon ou défi)
        basée sur les informations de l'étape actuelle.
        Appelle l'IA si nécessaire.
        Retourne un dictionnaire formaté pour l'overlay.
        """
        activity_type = step_data.get('type')
        print(f"[DEBUG LM] Preparing activity. Input step_data: {step_data}")
        activity_data = {'type': 'error', 'content': f'Type d\'étape inconnu: {activity_type}'}

        try:
            if activity_type == 'learn_kana':
                kana = step_data.get('kana')
                print(f"[DEBUG LM] Type: learn_kana for {kana}")
                # Utiliser l'IA pour obtenir des informations plus riches
                info = self.ai_agent.get_kana_info(kana)
                activity_data = {
                    'type': 'lesson_info',
                    'title': f"Apprendre: {kana}",
                    'content': info
                }

            elif activity_type == 'pronounce_kana':
                kana = step_data.get('kana')
                print(f"[DEBUG LM] Type: pronounce_kana for {kana}. Calling AI...")
                pronunciation_hint = self.ai_agent.get_kana_pronunciation(kana)
                print(f"[DEBUG LM] AI Result (pronunciation_hint for {kana}): {pronunciation_hint}")
                
                # Générer l'audio et stocker le chemin
                print(f"[DEBUG LM] Calling gTTS for {kana}...")
                audio_filepath = self._synthesize_audio(kana, lang='ja')
                print(f"[DEBUG LM] gTTS Result (audio_filepath for {kana}): {audio_filepath}")
                
                activity_data = {
                    'type': 'lesson_audio',
                    'title': f"Prononciation: {kana}",
                    'audio_ref': audio_filepath,
                    'pronunciation_hint': pronunciation_hint
                }

            elif activity_type == 'build_word_challenge':
                target_word = step_data.get('target_word')
                kana_needed = step_data.get('kana_needed', [])
                activity_data = {
                    'type': 'challenge_info',
                    'title': 'Défi: Construis le mot',
                    'content': f"Utilise les kana {kana_needed} pour former le mot '{target_word}'."
                }

            elif activity_type == 'pronounce_word':
                word = step_data.get('word')
                pronunciation_hint = self.ai_agent.get_word_pronunciation(word)
                # Générer l'audio avec gTTS
                audio_filepath = self._synthesize_audio(word, lang='ja')
                activity_data = {
                    'type': 'lesson_audio',
                    'title': f"Prononciation: {word}",
                    'audio_ref': audio_filepath,
                    'pronunciation_hint': pronunciation_hint
                }

            elif activity_type == 'translate_word_challenge':
                word = step_data.get('word')
                correct_translation = step_data.get('correct_translation')
                print(f"[DEBUG LM] Type: translate_word_challenge for {word}. Calling AI...")
                challenge_text = self.ai_agent.create_translation_challenge(word, correct_translation)
                print(f"[DEBUG LM] AI Result (challenge_text for {word}): {challenge_text}")
                
                # Parser la réponse de l'IA
                lines = challenge_text.split('\n')
                question = lines[0].replace('Question: ', '') if lines else f"Traduire: {word}"
                options_dict = {}
                correct_key = None
                
                try:
                    # Extraction des options et de la réponse correcte
                    options_section_started = False
                    for line in lines:
                        line = line.strip()
                        
                        if line.startswith('Options:'):
                            options_section_started = True
                            continue
                            
                        if options_section_started and line and line[0] in 'ABC' and ')' in line:
                            key = line[0]  # 'A', 'B', ou 'C'
                            val = line.split(')', 1)[1].strip()
                            options_dict[key] = val
                        
                        if line.startswith('Réponse Correcte:'):
                            correct_key = line.split(':', 1)[1].strip()
                    
                    # Vérification des données extraites
                    if not options_dict or not correct_key:
                        raise ValueError("Impossible d'extraire les options ou la réponse correcte")
                        
                except Exception as e:
                    print(f"Erreur parsing défi traduction: {e}\nTexte IA: {challenge_text}")
                    # Fallback simple
                    options_dict = {'A': correct_translation, 'B': 'Autre option', 'C': 'Troisième option'}
                    correct_key = 'A'

                activity_data = {
                    'type': 'challenge_qcm',
                    'title': 'Défi Traduction',
                    'question': question,
                    'options': options_dict,
                    'correct_key': correct_key
                }
                
            elif activity_type == 'learn_word':
                word = step_data.get('word', '?')
                kana = step_data.get('kana', [])
                print(f"[DEBUG LM] Type: learn_word for {word}")
                # Pour l'instant, juste une leçon simple affichant le mot et ses kana
                activity_data = {
                    'type': 'lesson_info', 
                    'title': f"Apprendre le mot: {word}",
                    'content': f"Ce mot s'écrit avec : {' '.join(kana)}"
                }
            elif activity_type == 'learn_phrase':
                phrase = step_data.get('phrase', '?')
                print(f"[DEBUG LM] Type: learn_phrase for {phrase}")
                # Leçon simple affichant la phrase
                activity_data = {
                    'type': 'lesson_info', 
                    'title': "Apprendre la phrase",
                    'content': phrase
                }
            elif activity_type == 'pronounce_phrase':
                phrase = step_data.get('phrase', '?')
                print(f"[DEBUG LM] Type: pronounce_phrase for {phrase}. Calling gTTS...")
                # Obtenir prononciation TEXTUELLE via IA (Optionnel, non implémenté ici)
                # pronunciation_hint = self.ai_agent.get_phrase_pronunciation(phrase) 
                pronunciation_hint = "(Prononciation de la phrase)" # Placeholder
                # Générer l'audio avec gTTS
                audio_filepath = self._synthesize_audio(phrase, lang='ja')
                print(f"[DEBUG LM] gTTS Result (audio_filepath for {phrase}): {audio_filepath}")
                activity_data = {
                    'type': 'lesson_audio', # Réutiliser le même type d'overlay
                    'title': f"Prononciation Phrase",
                    'audio_ref': audio_filepath,
                    'pronunciation_hint': phrase # Afficher la phrase elle-même pour l'instant
                }
            elif activity_type == 'final_reward':
                # Génération des paroles de chanson si vous avez une liste de mots appris
                word_list = step_data.get('learned_words', ['こんにちは', 'ありがとう'])
                lyrics = self.ai_agent.generate_song_lyrics_jp(word_list)
                song_title = step_data.get('song_title', 'Chanson japonaise')
                
                # Générer l'audio pour les paroles
                audio_filepath = self._synthesize_audio(lyrics, lang='ja')
                
                activity_data = {
                    'type': 'reward',
                    'title': song_title,
                    'content': lyrics,
                    'audio_ref': audio_filepath
                }

        except Exception as e:
            print(f"ERREUR dans prepare_learning_activity pour type {activity_type}: {e}")
            activity_data = {'type': 'error', 'content': f"Erreur préparation étape: {e}"}

        print(f"[DEBUG LM] Activity prepared: {activity_data}")
        activity_data['original_step_type'] = activity_type 
        return activity_data

    def check_qcm_answer(self, activity_data, selected_key):
        """Vérifie la réponse pour un QCM"""
        if activity_data.get('type') == 'challenge_qcm':
            return selected_key == activity_data.get('correct_key')
        return False