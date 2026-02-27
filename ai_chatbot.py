
from dotenv import load_dotenv
load_dotenv()

import requests
import streamlit as st
import pandas as pd
import os
import google.generativeai as genaI
from PIL import Image
from datetime import datetime

# Configure 
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
genaI.configure(api_key=GOOGLE_API_KEY)

# Function to get Gemini response
def get_gemini_response(input_prompt, image_data=None):
    model = genaI.GenerativeModel('gemini-2.5-flash')
    content = [input_prompt]

    if image_data:
        content.extend(image_data)

    try:
        response = model.generate_content(content)
        return response.text
    except Exception as e:
        return f"Error generating response: {str(e)}"

# Function to setup image data
def input_image_setup(uploaded_file):
    if uploaded_file is not None:
        bytes_data = uploaded_file.getvalue()
        image_parts = [{
            "mime_type": uploaded_file.type,
            "data": bytes_data
        }]
        return image_parts
    return None

# App layout
st.set_page_config(page_title="AI WELLNESS AND FITNESS BUDDY", layout="wide")
st.header("🤖 AI WELLNESS AND FITNESS BUDDY 🥗💪")

# Initialize session state
if 'personalized_profile' not in st.session_state:
    st.session_state.personalized_profile = {
        'objectives': 'Lose 3 kg in 3 months',
        'gender': 'Male\Female\Other',
        'concerns': 'Knee pain',
        'schedule': '30 minute jog 4x/week',
        'preferences': 'Vegetarian\nHigh protein',
        'limitations': 'None'
    }

# Function for workout recommendations
def get_workout_recommendation(goal, experience, equipment):
    # Sample rule-based database
    workouts = {
        'weight_loss': {
            'beginner': 'HIIT Cardio - 20 mins',
            'advanced': 'Circuit Training - 45 mins'
        },
        'weight_gain': {
            'beginner': 'Strength Training - 30 mins',
            'advanced': 'Progressive Overload - 60 mins'
        },
        'muscle_gain': {
            'beginner': 'Full Body Dumbbell - 30 mins',
            'advanced': 'Heavy Lifting Split - 60 mins'
        }
    }
    
    # Recommendation logic
    if goal in workouts:
        plan = workouts[goal].get(experience, 'General Fitness')
        return f"Recommended Plan: {plan} using {equipment}"
    else:
        return "Plan not found."

# --- Data Logging Functions ---

def log_water_intake(amount):
    """Appends water intake record to a text file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("water_log.txt", "a") as f:
        f.write(f"[{timestamp}] Water Intake: {amount} ml\n")

def log_sleep_duration(hours):
    """Appends sleep duration record to a text file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("sleep_log.txt", "a") as f:
        f.write(f"[{timestamp}] Sleep Duration: {hours} hours\n")

# Right sidebar for personalized profile
with st.sidebar:
    st.subheader("Your Personalized Profile")
    
    your_objectives = st.text_area("Your Objectives",
                                  value=st.session_state.personalized_profile['objectives'])
    gender = st.text_area("Gender",
                          value=st.session_state.personalized_profile['gender'])
    health_concerns = st.text_area("Health Concerns",
                                   value=st.session_state.personalized_profile['concerns'])
    exercise_schedule = st.text_area("Exercise Schedule",
                                     value=st.session_state.personalized_profile['schedule'])
    food_preferences = st.text_area("Food Preferences",
                                    value=st.session_state.personalized_profile['preferences'])
    dietary_limitations = st.text_area("Dietary Limitations",
                                       value=st.session_state.personalized_profile['limitations'])
    
    if st.button("Change Profile"):
        st.session_state.personalized_profile = {
            'objectives': your_objectives,
            'gender': gender,
            'concerns': health_concerns,
            'schedule': exercise_schedule,
            'preferences': food_preferences,
            'limitations': dietary_limitations
        }
        st.success("Profile Changed!")

# Main content area - Create tabs properly
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Personalized Diet Plan", "Workout Recommendations", "Water Intake And Sleep Tracker", "Smart Nutrition Scan", "Extra Health Advice"])
with tab1:
    st.subheader("Personalized Diet Plan")

    col1, col2 = st.columns(2)

    with col1:
        st.write("### Your Daily Requirements")
        user_input = st.text_area("Explain any specific need for yourself")

    with col2:
        st.write("Your Personalized Profile")
        st.json(st.session_state.personalized_profile)

    if st.button("Generate Personalized Diet Plan"):
        if not any(st.session_state.personalized_profile.values()):
            st.warning("Please first complete your personalized profile in the right sidebar")
        else:
            with st.spinner("Creating your personalized diet plan...."):
                # Construct the prompt
                prompt = f"""
                Create a personalized diet plan according to the following personalized profile

                Your Objectives: {st.session_state.personalized_profile['objectives']}
                Gender: {st.session_state.personalized_profile['gender']}
                Health Concerns: {st.session_state.personalized_profile['concerns']}
                Exercise Schedule: {st.session_state.personalized_profile['schedule']}
                Food Preferences: {st.session_state.personalized_profile['preferences']}
                Dietary Limitations: {st.session_state.personalized_profile['limitations']}

                Additional requirements: {user_input if user_input else "None specified"}

                Provide:
                1. A 7 day diet plan with all day meals 
                2. Nutritional breakdown for each day (calories, macros) 
                3. Explanations for why each meal was chosen
                4. Shopping list organized by category for each day
                5. Preparation tips and time saving suggestions
                6. Weekly nutrition blueprint

                Format the output clearly with headings and bullet points.
                """

                response = get_gemini_response(prompt)

                st.subheader("Your Personalized Diet Plan")
                st.markdown(response)

                # Add download button 
                st.download_button(
                    label="Download Diet Plan",
                    data=response,
                    file_name="personalized_diet_plan.txt",
                    mime="text/plain"
                )

with tab2:
    st.subheader("Workout Recommendations")
    
    user_goal = st.selectbox("Goal", ['weight_loss', 'weight_gain', 'muscle_gain'])
    user_exp = st.selectbox("Experience Level", ['beginner', 'advanced'])
    
    if st.button("Get Workout Recommendation"):
        recommendation = get_workout_recommendation(user_goal, user_exp, 'dumbbells')
        st.write(recommendation)

with tab3: 
    st.subheader("Water Intake And Sleep Tracker")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("### Water Intake Tracker")
        water_amount = st.number_input("Enter water intake (ml):", min_value=0)
        if st.button("Log Water"):
            if water_amount > 0:
                log_water_intake(water_amount)
                st.success(f"Logged {water_amount} ml of water!")
                # simple advice
                if water_amount < 2000:
                    st.info("Try to drink at least 2 liters (2000 ml) of water per day for optimal hydration.")
                else:
                    st.info("Great job staying hydrated!")
    
    with col2:
        st.write("### Sleep Duration Tracker")
        sleep_hours = st.number_input("Enter sleep duration (hours):", min_value=0.0, step=0.5)
        if st.button("Log Sleep"):
            if sleep_hours > 0:
                log_sleep_duration(sleep_hours)
                st.success(f"Logged {sleep_hours} hours of sleep!")
                # simple sleep advice
                if sleep_hours < 7:
                    st.info("Aim for 7–9 hours of sleep per night for optimal health.")
                elif sleep_hours > 9:
                    st.info("More than 9 hours can be too much; balance is key.")
                else:
                    st.info("Nice! You're getting a healthy amount of sleep.")

with tab4:  
    st.subheader("Smart Nutrition Scan")

    uploaded_file = st.file_uploader("Upload an image of your food",
                                     type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Upload Food Image.", use_column_width=True)

        if st.button("Scan Food"):
            with st.spinner("Scanning Your Food..."):
                image_data = input_image_setup(uploaded_file)
                
                prompt = f"""
                You are an expert nutritionist. Scan this food image.

                Provide detailed information about:
                -Estimated calories
                -Macronutrient breakdown
                -Potential health benefits
                -Any concerns based on common dietary restrictions
                -Suggested portion sizes

                If the food contains multiple items, scan each separately.
                """
                response = get_gemini_response(prompt, image_data)
                st.subheader("Nutrition Scan Results")
                st.markdown(response)

with tab5:
    st.subheader("Extra Health Advice")      

    health_query = st.text_input("Ask any health/nutrition/diet-related question",
                                 placeholder="e.g., 'Can you suggest a healthy meal plan for a diabetic?'")  

    if st.button("Get Expert Advice"):
        if not health_query:
            st.warning("Please enter a health question")      
        else:
            with st.spinner("Researching your question..."):
                prompt = f"""
                You are a certified nutritionist and diet and health expert.
                Provide detailed, science-backed advice about:
                {health_query}

                Consider the user's personalized profile:
                {st.session_state.personalized_profile}

                Include:
                1. Clear explanation of the science
                2. Practical recommendations
                3. Any relevant precautions
                4. References to studies (when applicable)
                5. Suggested foods/supplements if appropriate

                Use simple language but maintain accuracy.
                """

                response = get_gemini_response(prompt)
                st.subheader("Extra Health Advice")
                st.markdown(response)

                       




                         
        


            




    

            