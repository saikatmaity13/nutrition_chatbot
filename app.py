from flask import Flask, request, jsonify, render_template
import re
from prepare_data import load_and_prepare_data
from diet_generator import generate_diet_plan, swap_meal
from nlp_processor import train_nlp_models, process_message

app = Flask(__name__)

# --- Train and load NLP models on startup ---
print("Training NLP models...")
nlp_ner, nlp_intent = train_nlp_models()
print("NLP models ready.")

# In-memory storage for the user's session
user_session = {
    "last_plan": None,
    "diet_type": "non-vegan",
    "calorie_goal": 2000
}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chatbot-response', methods=['POST'])
def chatbot_response():
    data = request.json
    user_message = data.get('message', '').lower()

    # Process message with NLP models
    intent, entities = process_message(user_message, nlp_ner, nlp_intent)
    
    # --- Handle Intents and Entities ---
    if intent == 'swap_meal':
        meal_to_swap = entities.get("MEAL_TYPE", "").capitalize()
        if meal_to_swap and user_session["last_plan"]:
            bf, lu, di, sn = load_and_prepare_data(diet_type=user_session["diet_type"])
            new_plan = swap_meal(meal_to_swap, user_session["last_plan"], bf, lu, di, sn)
            user_session["last_plan"] = new_plan
            reply = format_plan_as_html(new_plan)
            return jsonify({'reply': reply})
        else:
            return jsonify({'reply': "I can't swap a meal because no plan has been generated yet. Please ask for a plan first."})

    elif intent == 'generate_plan':
        # Update session with extracted entities
        if "CALORIES" in entities:
            # Extract just the number from the entity
            cal_match = re.search(r'\d+', entities["CALORIES"])
            if cal_match:
                user_session["calorie_goal"] = int(cal_match.group(0))
        
        if "DIET_TYPE" in entities:
            # Normalize diet type
            diet_type_text = entities["DIET_TYPE"].lower()
            if "non-vegan" in diet_type_text or "non vegan" in diet_type_text:
                user_session["diet_type"] = "non-vegan"
            elif "vegan" in diet_type_text:
                 user_session["diet_type"] = "vegan"

        bf, lu, di, sn = load_and_prepare_data(diet_type=user_session["diet_type"])
        if bf is None or (bf.empty and lu.empty and di.empty and sn.empty):
            return jsonify({'reply': f"Sorry, I couldn't find any food options for a {user_session['diet_type']} diet."})
        
        new_plan = generate_diet_plan(user_session["calorie_goal"], bf, lu, di, sn, diet_type=user_session["diet_type"])
        user_session["last_plan"] = new_plan
        reply = format_plan_as_html(new_plan)
        return jsonify({'reply': reply})
        
    elif intent == 'greeting':
        return jsonify({'reply': "Hello! How can I help you with your diet plan today?"})

    else:
        return jsonify({'reply': "I'm sorry, I didn't understand that. You can ask me to generate a diet plan or swap a meal."})

def format_plan_as_html(plan):
    if not plan or 'Breakfast' not in plan:
        return "Sorry, I couldn't generate a plan."
    calorie_goal = user_session.get('calorie_goal', 'your target')
    diet_type = user_session.get('diet_type', 'selected')
    response_html = f"Here is a sample **{diet_type}** diet plan for **{calorie_goal} kcal**:<br><br>"
    meal_order = ["Breakfast", "Lunch", "Dinner", "Snack"]
    for meal in meal_order:
        details = plan.get(meal)
        if isinstance(details, dict):
            food_item = details['Food_Item']
            calories = details['Calories (kcal)']
            quantity = "(1 serving)"
            response_html += (f"<div>- **{meal}**: {food_item} {quantity} (~{calories} kcal) "
                            f"<button class='swap-btn' onclick='swapMeal(\"{meal}\")'>Swap</button></div>")
    response_html += f"<br>**Total Estimated Calories**: {plan['Total_Estimated_Calories']} kcal"
    return response_html

if __name__ == '__main__':
    app.run(debug=True, port=5000)