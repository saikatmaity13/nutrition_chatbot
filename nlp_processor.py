import spacy
from spacy.training.example import Example

# --- 1. Define Training Data ---
# In a real project, you would have dozens or hundreds of examples.
TRAIN_DATA = [
    ("generate a 2000 calorie plan", {"entities": [(11, 15, "CALORIES")]}),
    ("i want a 1500 kcal vegan diet", {"entities": [(9, 13, "CALORIES"), (19, 24, "DIET_TYPE")]}),
    ("show me a non-vegan plan for 1800 calories", {"entities": [(10, 19, "DIET_TYPE"), (29, 33, "CALORIES")]}),
    ("swap my breakfast", {"entities": [(8, 17, "MEAL_TYPE")]}),
    ("can you change the lunch?", {"entities": [(19, 24, "MEAL_TYPE")]}),
    ("i need a vegan diet", {"entities": [(9, 14, "DIET_TYPE")]})
]

INTENT_TRAIN_DATA = {
    "generate_plan": ["give me a diet plan", "i need a 2000 calorie plan", "show me a vegan meal plan"],
    "swap_meal": ["can you change my lunch", "swap the snack", "i want a different breakfast"],
    "greeting": ["hello", "hi", "hey there"]
}

def train_nlp_models():
    """
    Trains a custom NER model and an intent classification model using spaCy.
    """
    # --- Train NER Model ---
    nlp_ner = spacy.blank("en")  # Create a blank English model
    ner = nlp_ner.add_pipe("ner", last=True)

    # Add entity labels to the NER pipeline
    for _, annotations in TRAIN_DATA:
        for ent in annotations.get("entities"):
            ner.add_label(ent[2])

    # Disable other pipes during training for efficiency
    with nlp_ner.select_pipes(enable="ner"):
        optimizer = nlp_ner.begin_training()
        for _ in range(10):  # Loop for 10 training iterations
            for text, annotations in TRAIN_DATA:
                doc = nlp_ner.make_doc(text)
                example = Example.from_dict(doc, annotations)
                nlp_ner.update([example], sgd=optimizer)

    # --- Train Intent Classification Model ---
    nlp_intent = spacy.blank("en")
    textcat = nlp_intent.add_pipe("textcat")
    for intent, phrases in INTENT_TRAIN_DATA.items():
        textcat.add_label(intent)
    
    with nlp_intent.select_pipes(enable="textcat"):
        optimizer = nlp_intent.begin_training()
        for _ in range(10):
            for intent, phrases in INTENT_TRAIN_DATA.items():
                for phrase in phrases:
                    doc = nlp_intent.make_doc(phrase)
                    example = Example.from_dict(doc, {"cats": {intent: 1}})
                    nlp_intent.update([example], sgd=optimizer)

    print("NLP models trained successfully.")
    return nlp_ner, nlp_intent

def process_message(text, nlp_ner, nlp_intent):
    """
    Processes a user message to extract intent and entities.
    """
    # Extract entities
    doc_ner = nlp_ner(text)
    entities = {ent.label_: ent.text for ent in doc_ner.ents}

    # Extract intent
    doc_intent = nlp_intent(text)
    # Get the intent with the highest score
    intent = max(doc_intent.cats, key=doc_intent.cats.get)

    return intent, entities