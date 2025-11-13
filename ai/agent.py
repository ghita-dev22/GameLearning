
import boto3
import json
import os
from dotenv import load_dotenv
# Importer les nouveaux prompts
from .prompts import (
    GET_KANA_INFO_PROMPT,
    GET_KANA_PRONUNCIATION_PROMPT,
    GET_WORD_PRONUNCIATION_PROMPT,
    TRANSLATE_JP_TO_FR_PROMPT,
    GENERATE_SENTENCE_JP_PROMPT,
    CREATE_TRANSLATION_CHALLENGE_PROMPT,
    GENERATE_SONG_LYRICS_JP_PROMPT
)

# Charger les variables d'environnement depuis le fichier .env
load_dotenv()

class AIAgent:
    def __init__(self, model_id="amazon.nova-lite-v1:0"):
        """
        Initialize the AI agent with AWS Bedrock
        Charge les identifiants depuis les variables d'environnement.
        
        Args:
            model_id: The ID of the AWS Bedrock model to use
        """
        # Récupérer la région depuis les variables d'environnement ou utiliser une valeur par défaut
        region = os.getenv("AWS_DEFAULT_REGION", "us-east-1") 
        print(f"[DEBUG] Initializing Bedrock client in region: {region} for model: {model_id}")
        
        # boto3 utilisera automatiquement les variables d'environnement
        # AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY si elles sont définies.
        # Pas besoin de les passer explicitement ici si load_dotenv() a fonctionné.
        self.bedrock_runtime = boto3.client(
            service_name="bedrock-runtime",
            region_name=region 
            # Si vous n'utilisez PAS de variables d'env, vous mettriez les clés ici:
            # aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"), 
            # aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        )
        self.model_id = model_id
    
    def _invoke_model(self, prompt, max_tokens=500):
        """
        Invoke the AWS Bedrock model with a prompt.
        Adapts the request body based on the model provider.
        
        Args:
            prompt: The prompt to send to the model
            max_tokens: Maximum number of tokens to generate
            
        Returns:
            The model's response text
        """
        request_body = {}
        accept = 'application/json'
        contentType = 'application/json'

        # Adapter le corps de la requête
        if "amazon.nova-lite" in self.model_id:
             # --- Format SPÉCIFIQUE pour Amazon Nova Lite --- 
            request_body = {
                "inferenceConfig": {
                    "max_new_tokens": max_tokens
                    # On peut ajouter d'autres paramètres Nova ici si nécessaire
                },
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "text": prompt # Le prompt est dans ce dictionnaire
                            }
                        ]
                    }
                ]
            }
            # Note: La documentation Nova suggère aussi des paramètres comme temperature,
            # top_p, etc. dans inferenceConfig si on veut les ajuster.

        elif "anthropic" in self.model_id:
            # Format pour Anthropic Claude
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt # Différent de Nova
                    }
                ]
            }
        elif "amazon.titan" in self.model_id:
            # Format pour Amazon Titan Text (Gardé comme fallback si besoin)
            request_body = {
                "inputText": prompt,
                "textGenerationConfig": {
                    "maxTokenCount": max_tokens,
                    "stopSequences": [],
                    "temperature": 0.7, 
                    "topP": 0.9 
                }
            }
        else:
            # Erreur si modèle non supporté par ce code
            print(f"ERREUR: Format de requête inconnu pour le modèle {self.model_id}.")
            return f"Erreur IA: Modèle {self.model_id} non supporté par le formatage actuel."

        print(f"[DEBUG] Request Body for {self.model_id}: {json.dumps(request_body)}") # DEBUG Ajouté

        try:
            response = self.bedrock_runtime.invoke_model(
                body=json.dumps(request_body),
                modelId=self.model_id,
                accept=accept,
                contentType=contentType
            )
            
            response_body = json.loads(response.get('body').read().decode('utf-8'))
            print(f"[DEBUG] Raw Response Body: {response_body}") # DEBUG Ajouté
            
            # Adapter l'extraction de la réponse
            response_text = ""
            # --- Extraction pour Nova Lite (CORRIGÉE) --- 
            if "amazon.nova-lite" in self.model_id:
                try:
                    # Accéder à output -> message -> content (qui est une liste) -> premier élément -> text
                    response_text = response_body['output']['message']['content'][0]['text']
                except (KeyError, IndexError, TypeError) as e:
                     print(f"ERREUR: Impossible d'extraire le texte de la réponse Nova Lite. Structure inattendue ? Erreur: {e}")
                     print(f"Structure reçue: {response_body}")
                     response_text = "Erreur: Format réponse IA inconnu (Nova Lite)" # Message d'erreur spécifique
            
            elif "anthropic" in self.model_id:
                if response_body.get('content') and isinstance(response_body['content'], list) and len(response_body['content']) > 0:
                    response_text = response_body['content'][0].get('text', '')
            elif "amazon.titan" in self.model_id:
                if response_body.get('results') and isinstance(response_body['results'], list) and len(response_body['results']) > 0:
                     response_text = response_body['results'][0].get('outputText', '')
                else: 
                     response_text = response_body.get('outputText', '')
            else:
                response_text = str(response_body)

            # --- Vérification finale --- 
            if not response_text or response_text.startswith("Erreur:"):
                 print(f"Réponse IA vide ou erreur lors de l'extraction pour {self.model_id}: {response_body}")
                 # Si response_text contient déjà un message d'erreur, le renvoyer
                 if not response_text.startswith("Erreur:"):
                    response_text = "Erreur: Réponse IA vide ou format inconnu." 
                 # Ne pas strip() les messages d'erreur
                 return response_text 
            
            print(f"[DEBUG] Extracted Response Text: {response_text}") 
            return response_text.strip()

        except Exception as e:
            # Afficher l'erreur AWS spécifique si possible
            error_code = getattr(e, 'response', {}).get('Error', {}).get('Code', 'Unknown')
            error_message = getattr(e, 'response', {}).get('Error', {}).get('Message', str(e))
            print(f"Erreur lors de l'appel à Bedrock ({error_code}): {error_message}")
            # Renvoyer un message plus spécifique pour les erreurs communes
            if error_code == 'AccessDeniedException':
                 return "Erreur IA: Accès refusé. Vérifiez les permissions IAM et l'accès au modèle dans la console Bedrock."
            elif error_code == 'ValidationException':
                 return f"Erreur IA: Validation échouée. Le format de la requête est probablement incorrect pour le modèle {self.model_id}. Détails: {error_message}"
            elif error_code == 'UnrecognizedClientException':
                 return "Erreur IA: Identifiants AWS invalides. Vérifiez les clés dans .env ou la configuration AWS."
            return f"Erreur IA ({error_code}): {error_message}" # Erreur générique

    # --- Nouvelles méthodes pour l'apprentissage du Japonais ---

    def get_kana_info(self, kana):
        """Obtenir des informations sur un Kana."""
        prompt = GET_KANA_INFO_PROMPT.format(kana=kana)
        return self._invoke_model(prompt, max_tokens=100)

    def get_kana_pronunciation(self, kana):
        """Obtenir l'aide à la prononciation d'un Kana."""
        prompt = GET_KANA_PRONUNCIATION_PROMPT.format(kana=kana)
        return self._invoke_model(prompt, max_tokens=50)

    def get_word_pronunciation(self, word):
        """Obtenir l'aide à la prononciation d'un mot."""
        prompt = GET_WORD_PRONUNCIATION_PROMPT.format(word=word)
        return self._invoke_model(prompt, max_tokens=100)

    def translate_jp_to_fr(self, word):
        """Traduire un mot japonais en français."""
        prompt = TRANSLATE_JP_TO_FR_PROMPT.format(word=word)
        # On s'attend à une réponse très courte
        return self._invoke_model(prompt, max_tokens=20) 

    def generate_sentence_jp(self, word):
        """Générer une phrase japonaise simple utilisant un mot."""
        prompt = GENERATE_SENTENCE_JP_PROMPT.format(word=word)
        return self._invoke_model(prompt, max_tokens=100)

    def create_translation_challenge(self, word, correct_translation):
        """Créer un défi de traduction QCM."""
        prompt = CREATE_TRANSLATION_CHALLENGE_PROMPT.format(
            word=word,
            correct_translation=correct_translation
        )
        # Le prompt demande un format spécifique
        return self._invoke_model(prompt, max_tokens=200) 

    def generate_song_lyrics_jp(self, word_list):
        """Générer des paroles de chanson simples (optionnel)."""
        prompt = GENERATE_SONG_LYRICS_JP_PROMPT.format(
            word_list=", ".join(word_list) # Convertit la liste en chaîne
        )
        return self._invoke_model(prompt, max_tokens=150)

    # --- Anciennes méthodes supprimées --- 
    # def get_translation(self, word, source_language="french", target_language="english"): ...
    # def generate_grammar_lesson(self, topic, difficulty="beginner"): ...
    # def generate_sentence_with_word(self, word, difficulty="beginner"): ...

# Fin de la classe AIAgent