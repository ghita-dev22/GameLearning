

# Obtenir des informations de base sur un caractère Kana (Hiragana ou Katakana)
GET_KANA_INFO_PROMPT = """
Explique brièvement le caractère japonais suivant : {kana}
Indique s'il s'agit d'un Hiragana ou d'un Katakana.
Donne une information clé sur son utilisation ou un exemple de mot simple l'utilisant.
Réponds en français, de manière concise (1-2 phrases maximum).
"""

# Obtenir une aide textuelle pour la prononciation d'un Kana
GET_KANA_PRONUNCIATION_PROMPT = """
Donne une description simple en français de la prononciation du caractère japonais : {kana}
Utilise des comparaisons avec des sons français si possible.
Exemple: 'Se prononce comme le 'ka' dans 'karaté'.'
Réponds de manière très concise (1 phrase).
"""

# Obtenir une aide textuelle pour la prononciation d'un mot japonais
GET_WORD_PRONUNCIATION_PROMPT = """
Donne une description simple en français de la prononciation du mot japonais : {word}
Décompose le mot en syllabes si utile. Utilise des comparaisons avec des sons français.
Réponds de manière concise.
"""

# Traduire un mot japonais simple en français
TRANSLATE_JP_TO_FR_PROMPT = """
Traduis le mot japonais suivant en français : {word}
Donne la traduction la plus courante et la plus simple.
Renvoie UNIQUEMENT le mot français traduit, sans phrases ou explications supplémentaires.
"""

# Générer une phrase japonaise simple utilisant un mot donné
# (Pourrait être étendu pour utiliser plusieurs mots)
GENERATE_SENTENCE_JP_PROMPT = """
Crée une phrase japonaise très simple (niveau débutant) qui utilise le mot : {word}
La phrase doit être naturelle et grammaticalement correcte.
Renvoie UNIQUEMENT la phrase japonaise. N'inclus pas de traduction ni d'explication.
"""

# Créer un petit défi QCM basé sur un concept
# Exemple: Traduction JP -> FR
CREATE_TRANSLATION_CHALLENGE_PROMPT = """
Crée un petit défi de traduction pour le mot japonais '{word}'.
Le format doit être un QCM avec 3 options de réponse en français.
Une seule option doit être la traduction correcte ({correct_translation}). Les deux autres doivent être des distracteurs plausibles mais incorrects.
Le format de sortie doit être:
Question: Quelle est la traduction de {word} ?
Options:
A) [Option 1]
B) [Option 2]
C) [Option 3]
Réponse Correcte: [A, B ou C]

Ne renvoie rien d'autre que ce format.
"""

# (Optionnel/Avancé) Générer des paroles de chanson simples
GENERATE_SONG_LYRICS_JP_PROMPT = """
Crée des paroles de chanson très simples en japonais (2-4 lignes) sur le thème de l'apprentissage ou de l'amitié, en utilisant si possible certains des mots suivants : {word_list}
Les paroles doivent être adaptées à un débutant complet.
Renvoie uniquement les paroles en japonais.
"""

# Vous pouvez ajouter d'autres prompts ici pour des défis de construction,
# des explications grammaticales spécifiques, etc.