import streamlit as st
from chatbotbackend import chat, chat_memory, chain, rag_response
import time
import pdfplumber

if "prompt_to_ai" not in st.session_state:
    st.session_state.prompt_to_ai = True

if "prompt" not in st.session_state:
    st.session_state.prompt = None


st.title("Hi, This is the TGHC Chat Bot")

intro_messages = [
    'Greetings from TGHC - The Good Health Clinic ! India\'s No. 1 whole person care program with 40+ health and wellness programs. ',
    'Please double-check my responses and sources as they may not always be accurate. You shouldn\'t rely on this information to make (or refrain from making) any decisions. Always consult with your doctor or a healthcare professional for medical advice.',
    'TGHC protects your document and data privacy. We do not store any of your personal data. Your data is safe with us. [Terms & Conditions](https://member.tghclinic.com/#/terms-conditions)',
]
for msg in intro_messages:
    with st.chat_message("assistant"):
        st.markdown(msg)


def add_chat(role, text):
    with st.chat_message(role):
        st.markdown(text)
    st.session_state.chat_history.append({"role": role, "text": text})
    return

def button_maker(num_buttons, options, text_to_display = None, state_name = None, confirm_state = None):
    if text_to_display and not st.session_state[state_name]:
        add_chat("assistant", text_to_display)
        st.session_state[state_name] = True
    button_list = st.columns(num_buttons)
    choice = None
    for i, button in enumerate(button_list):
        with button:
            if st.button(options[i], use_container_width = True):
                choice = options[i]
                st.session_state[confirm_state] = True
    return choice

def add_question(options, question, agent_response, agent_prompt, confirm_state):
    if not st.session_state[confirm_state]:
        st.session_state[agent_response] = button_maker(len(options), \
                        options, \
                        question, \
                        agent_prompt, \
                        confirm_state)
        
        if (not st.session_state[agent_prompt]) or st.session_state[agent_response]:
            st.session_state[agent_prompt] = True
        
        if (not st.session_state[agent_prompt]) or st.session_state.prompt:
            st.session_state[agent_prompt] = True
            st.session_state[agent_response] = st.session_state.prompt
            st.session_state[confirm_state] = True
            st.session_state.prompt = None

        if st.session_state[confirm_state]:
            add_chat("user", f"{st.session_state[agent_response]}")
            st.rerun()
    return

pre_made = None

if "pre_made" not in st.session_state:
    st.session_state.pre_made = None

if "menu_disp" not in st.session_state:
    st.session_state.menu_disp = False

if "memory" not in st.session_state:
    st.session_state.memory = chat_memory()

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])



# DIET PLAN SESSION STATES
diet_plan_list = ["preference", "goal", "cuisine", "num_meals", "conditions"]
diet_plan_sublist = ["", "prompt", "confirm"]
for requirement in diet_plan_list:
    for sub_requirement in diet_plan_sublist:
        if sub_requirement == "":
            if f"diet_plan_{requirement}" not in st.session_state:
                st.session_state[f"diet_plan_{requirement}"] = None
        else:
            if f"diet_plan_{requirement}_{sub_requirement}" not in st.session_state:
                st.session_state[f"diet_plan_{requirement}_{sub_requirement}"] = False
if "diet_plan_summary" not in st.session_state:
    st.session_state["diet_plan_summary"] = False

# SUMMARY REPORT STATES
if "summary_report_upload" not in st.session_state:
    st.session_state["summary_report_upload"] = False
if "summary_report_text" not in st.session_state:
    st.session_state["summary_report_text"] = None

# EXERCISE PLAN SESSION STATES
exercise_plan_list = ["goal", "activity_level", "time_availability", "equip_access", "workout_type", "medical_cond"]
exercise_plan_sublist = ["", "prompt", "confirm"]
for requirement in exercise_plan_list:
    for sub_requirement in exercise_plan_sublist:
        if sub_requirement == "":
            if f"exercise_plan_{requirement}" not in st.session_state:
                st.session_state[f"exercise_plan_{requirement}"] = None
        else:
            if f"exercise_plan_{requirement}_{sub_requirement}" not in st.session_state:
                st.session_state[f"exercise_plan_{requirement}_{sub_requirement}"] = False
if "exercise_plan_summary" not in st.session_state:
    st.session_state["exercise_plan_summary"] = False

#SYMPTOM CHECKER SESSION STATES
symptom_checker_list = ["symptom", "time", "severity", "location", "triggers", "medical_cond", "pattern", "relief", "gender"]
symptom_checker_sublist = ["", "prompt", "confirm"]
for requirement in symptom_checker_list:
    for sub_requirement in exercise_plan_sublist:
        if sub_requirement == "":
            if f"symptom_checker_{requirement}" not in st.session_state:
                st.session_state[f"symptom_checker_{requirement}"] = None
        else:
            if f"symptom_checker_{requirement}_{sub_requirement}" not in st.session_state:
                st.session_state[f"symptom_checker_{requirement}_{sub_requirement}"] = False
if "symptom_checker_summary" not in st.session_state:
    st.session_state["symptom_checker_summary"] = False

#GENERAL WELL BEING SESSION STATES
gen_wellbeing_list = [
    "overall_wellbeing", "physical_health", "sleep", "exercise_frequency", 
    "stress_level", "emotional_wellbeing", "social_interaction", 
    "mindfulness_practices", "diet_habits", "hydration", 
    "life_goals", "challenges", "improvement_area"
]
gen_wellbeing_sublist = ["", "prompt", "confirm"]
for requirement in gen_wellbeing_list:
    for sub_requirement in gen_wellbeing_sublist:
        if sub_requirement == "":
            if f"gen_wellbeing_{requirement}" not in st.session_state:
                st.session_state[f"gen_wellbeing_{requirement}"] = None
        else:
            if f"gen_wellbeing_{requirement}_{sub_requirement}" not in st.session_state:
                st.session_state[f"gen_wellbeing_{requirement}_{sub_requirement}"] = False

if "gen_wellbeing_summary" not in st.session_state:
    st.session_state["gen_wellbeing_summary"] = False

#BEHAVIORIAL SESSION STATES
behavioral_nudge_list = [
    "goal_type", "current_habits", "motivation_level", "barriers",
    "support_needed", "nudge_frequency", "past_strategies", "commitment_level"
]
behavioral_nudge_sublist = ["", "prompt", "confirm"]
for requirement in behavioral_nudge_list:
    for sub_requirement in behavioral_nudge_sublist:
        if sub_requirement == "":
            if f"behavioral_nudge_{requirement}" not in st.session_state:
                st.session_state[f"behavioral_nudge_{requirement}"] = None
        else:
            if f"behavioral_nudge_{requirement}_{sub_requirement}" not in st.session_state:
                st.session_state[f"behavioral_nudge_{requirement}_{sub_requirement}"] = False

if "behavioral_nudge_summary" not in st.session_state:
    st.session_state["behavioral_nudge_summary"] = False


def menu():
    if not st.session_state.menu_disp:
        add_chat("assistant", 'How can I assist you today?')
        st.session_state.menu_disp = True
    if not st.session_state.pre_made:
        global pre_made
        pre_made = button_maker(7, ["Diet Plan", "Exercise Plan", "Summary Report", "Symptom Checker", "General Well Being", "Behavioral Nudge Recommender", "Start Meal Analyzer"])
        if pre_made:
            add_chat("user", f"{pre_made}")
            if pre_made == "Start Meal Analyzer":
                # Launch the Meal Analyzer script
                import subprocess
                subprocess.Popen(["streamlit", "run", "frontend.py"])  # Adjust the path to your frontend script
                st.success("Meal Analyzer is starting in a new tab...")
    return

def flush_states():
    st.session_state.menu_disp = False
    st.session_state.prompt_to_ai = True
    st.session_state.prompt = None
    st.session_state.pre_made = None

    for requirement in diet_plan_list:
        for sub_requirement in diet_plan_sublist:
            if sub_requirement == "":
                st.session_state[f"diet_plan_{requirement}"] = None
            else:
                st.session_state[f"diet_plan_{requirement}_{sub_requirement}"] = False
    st.session_state["diet_plan_summary"] = False

    st.session_state["summary_report_upload"] = False
    st.session_state["summary_report_text"] = None

    for requirement in exercise_plan_list:
        for sub_requirement in exercise_plan_sublist:
            if sub_requirement == "":
                st.session_state[f"exercise_plan_{requirement}"] = None
            else:
                st.session_state[f"exercise_plan_{requirement}_{sub_requirement}"] = False
    st.session_state["exercise_plan_summary"] = False

    for requirement in symptom_checker_list:
        for sub_requirement in symptom_checker_sublist:
            if sub_requirement == "":
                st.session_state[f"symptom_checker_{requirement}"] = None
            else:
                st.session_state[f"symptom_checker_{requirement}_{sub_requirement}"] = False
    st.session_state["symptom_checker_summary"] = False

    for requirement in gen_wellbeing_list:
        for sub_requirement in gen_wellbeing_sublist:
            if sub_requirement == "":
                st.session_state[f"gen_wellbeing_{requirement}"] = None
            else:
                st.session_state[f"gen_wellbeing_{requirement}_{sub_requirement}"] = False
    st.session_state["gen_wellbeing_summary"] = False

    for requirement in behavioral_nudge_list:
        for sub_requirement in behavioral_nudge_sublist:
            if sub_requirement == "":
                st.session_state[f"behavioral_nudge_{requirement}"] = None
            else:
                st.session_state[f"behavioral_nudge_{requirement}_{sub_requirement}"] = False
    st.session_state["behavioral_nudge_summary"] = False

    return

def close(agent):
    add_chat("assistant", f"Thank you for using our {agent}")
    flush_states()
    st.rerun()
    return

def call_ai(agent):
    if agent == "Diet Plan":
        add_chat("assistant", "Hang in there! We are finalising report!")

        prompt = f"Give me a diet plan for a person who is on a {st.session_state.diet_plan_preference} diet and has a taste for {st.session_state.diet_plan_cuisine} food. The person has a goal in mind, as he puts it: {st.session_state.diet_plan_goal}. The person has {st.session_state.diet_plan_num_meals} meals a day. Keep in mind this person has a few health conditions: {st.session_state.diet_plan_conditions}."
        
        with st.spinner("Generating Answer..."):
            response = chain(prompt, st.session_state.memory)

        add_chat("assistant", response)


    if agent == "Exercise Plan":
        add_chat("assistant", "Hang in there! We are finalising report!")

        prompt = f"You are a personal physical trainer. Give me an exercise plan to follow for each week for a person who wants to {st.session_state['exercise_plan_goal']}, who currently leads a {st.session_state['exercise_plan_activity_level']} lifestyle. They will be able to dedicate {st.session_state['exercise_plan_time_availability']} per day and has {st.session_state['exercise_plan_equip_access']} equipment access. They prefer workout type to be {st.session_state['exercise_plan_workout_type']}. Keep in mind the person has medical conditions: {st.session_state['exercise_plan_medical_cond']}. The time is a crucial factor. Make sure the plan abides strictly by the time availability mentioned. Also, just provide the exercise plan for one week."
        
        with st.spinner("Generating Answer..."):
            response = chain(prompt, st.session_state.memory)

        add_chat("assistant", response)
    
    if agent == "Symptom Checker":
        add_chat("assistant", "Hang in there! We are finalising report!")

        prompt = f"You are a doctor who is looking at symptom of patients and is giving potential reasons. Give me a potential diagnosis for a patient who has the following symptoms: {st.session_state['symptom_checker_symptom']} in the {st.session_state['symptom_checker_location']} area which was potentially triggered by: {st.session_state['symptom_checker_triggers']}. The patient has been facing this issue since {st.session_state['symptom_checker_time']}. The severity of the symptoms can be described as {st.session_state['symptom_checker_severity']}. The following seems to affect the issue: {st.session_state['symptom_checker_relief']}. Remember that the patient's gender is: {st.session_state['symptom_checker_gender']} and has the following medical history: {st.session_state['symptom_checker_medical_cond']}. Give an elaborate analysis."
        
        with st.spinner("Generating Answer..."):
            response = chain(prompt, st.session_state.memory)

        add_chat("assistant", response)

    
    if agent == "Summary Report":
        add_chat("assistant", "Creating Summary Report!. Please wait...")

        prompt = f"""Analyse the report given below:\n 
                    {st.session_state["summary_report_text"]}\n 
                    Before proceeding, analyse, if this is an actual diagnostic report. 
                    If this is not an actual report or completely unrelated to medical terms, say exactly the following statement: "Please make sure to upload the original lab report issued by the diagnostic lab. Pictures are likely to be misread by our AI.", and don't analyse further.\n
                    If the report is an actual report, proceed with the prompt.
                    The input for the medical values is given in the format: \n 
                    'medical term' 'value' 'range' \n 
                    Give me the name of the medical values analysed by the report and the detected values and the reference ranges in the format given below:\n
                    medical term, value, lower_bound - upper_bound\n
                    For each medical term write the values in one line and move to the next line for the next.
                    """
        with st.spinner("Generating Answer..."):
            response = chain(prompt, st.session_state.memory)
        response = response.split('\n')      
        
        list_with_values_lower = []
        list_with_values_higher = []
        for line in response:
            try:
                medical_term, value, bounds= line.split(',')
                medical_term = medical_term.strip(' ')
                value = (float)(value.strip(' '))
                if '-' in bounds:
                    lower_bound, upper_bound = bounds.split('-')
                    lower_bound = (float)(lower_bound.strip(' '))
                    upper_bound = (float)(upper_bound.strip(' ').split(' ')[0])
                elif '<' in bounds:
                    lower_bound, upper_bound = 0, (float)(bounds.split('<').strip(' '))
                elif '>' in bounds:
                    lower_bound, upper_bound = (float)(bounds.split('>').strip(' ')), 1000000
                else:
                    continue

                if value < lower_bound:
                    list_with_values_lower.append(medical_term)
                elif value > upper_bound:
                    list_with_values_higher.append(medical_term)
                else:
                    pass
            except:
                pass

        if len(list_with_values_lower) == 0 and len(list_with_values_higher) == 0:
            if response[0] == 'Please make sure to upload the original lab report issued by the diagnostic lab. Pictures are likely to be misread by our AI.':
                add_chat('assistant', response[0])
            else:
                add_chat("assistant", "All good! Keep up the good work!")
        elif len(list_with_values_higher) == 0:
            prompt = f"""There is a patient who has the following values lower than the reference range:{list_with_values_lower}\n
                        Give possible reason for each and also provide analysis for each in subpoints. Make sure you list all of these in one list.\n
                        After analysing all the points, in the end, give a possible diagnosis for the patient.
                        """
            with st.spinner("Generating Answer"):
                response = chain(prompt, st.session_state.memory)
            add_chat("assistant", response)
        elif len(list_with_values_lower) == 0:
            prompt = f"""There is a patient who has the following values higher than the reference range:{list_with_values_higher}\n
                        Give possible reason for each and also provide analysis for each in subpoints. Make sure you list all of these in one list.\n
                        After analysing all the points, in the end, give a possible diagnosis for the patient.
                        """
            with st.spinner("Generating Answer"):
                response = chain(prompt, st.session_state.memory)
            add_chat("assistant", response)
        else:
            prompt = f"""There is a patient who has the following values higher than the reference range:{list_with_values_higher} and values lower in the following: {list_with_values_lower}\n
                        Give possible reason for each and also provide analysis for each in subpoints. Make sure you list all of these in one list.\n
                        After analysing all the points, in the end, give a possible diagnosis for the patient.
                        """
            with st.spinner("Generating Answer"):
                response = chain(prompt, st.session_state.memory)
            add_chat("assistant", response)

    if agent == "General Well Being":
        add_chat("assistant", "We are preparing your well-being report. Please hold on!")

        prompt = f"""You are a wellness coach assessing a person's overall well-being based on their self-reported information. 
        Provide a holistic well-being summary and suggest a few areas to focus on for improvement if needed. 
        Here are the details:
        - Overall Well-Being: {st.session_state["gen_wellbeing_overall_wellbeing"]}
        - Physical Health: {st.session_state["gen_wellbeing_physical_health"]}
        - Sleep Duration: {st.session_state["gen_wellbeing_sleep"]}
        - Exercise Frequency: {st.session_state["gen_wellbeing_exercise_frequency"]}
        - Stress Level: {st.session_state["gen_wellbeing_stress_level"]}
        - Emotional Well-Being: {st.session_state["gen_wellbeing_emotional_wellbeing"]}
        - Social Interaction: {st.session_state["gen_wellbeing_social_interaction"]}
        - Mindfulness Practices: {st.session_state["gen_wellbeing_mindfulness_practices"]}
        - Diet Habits: {st.session_state["gen_wellbeing_diet_habits"]}
        - Hydration Level: {st.session_state["gen_wellbeing_hydration"]}
        - Life Goals: {st.session_state["gen_wellbeing_life_goals"]}
        - Main Challenges: {st.session_state["gen_wellbeing_challenges"]}
        - Area for Improvement: {st.session_state["gen_wellbeing_improvement_area"]}

        Make sure you speak like a physician to a patient. Also, add the fact the the recommendations are coming froma  public LLM, and advise them to speak to an actual doctor.
        """
        with st.spinner("Generating your personalized well-being assessment..."):
            response = chain(prompt, st.session_state.memory)
        add_chat("assistant", response)

    if agent == "Behavioral Nudge Recommender":
        add_chat("assistant", "One moment! We’re creating your behavioral nudge recommendations.")

        prompt = f"""You are a behavioral specialist providing practical nudge recommendations to help someone reach their goals. 
        The user wants to focus on: {st.session_state["behavioral_nudge_goal_type"]}. 
        Here are the user’s details:
        - Current Habits: {st.session_state["behavioral_nudge_current_habits"]}
        - Motivation Level: {st.session_state["behavioral_nudge_motivation_level"]}
        - Barriers: {st.session_state["behavioral_nudge_barriers"]}
        - Support Needed: {st.session_state["behavioral_nudge_support_needed"]}
        - Preferred Nudge Frequency: {st.session_state["behavioral_nudge_nudge_frequency"]}
        - Past Strategies Used: {st.session_state["behavioral_nudge_past_strategies"]}
        - Commitment Level: {st.session_state["behavioral_nudge_commitment_level"]}
        
        You are a physician who will provide specific recommendations on nudges that could help them build effective habits, overcome barriers, and stay motivated.\n
        Also make sure that you provide your response like a physician speaking to a patient. So, refer to the patient, as if you are speaking to them.\n
        Also add the fact that the responses are coming from a public LLM, so advise them to go and consult an actual doctor.
        """

        with st.spinner("Generating your personalized nudge recommendations..."):
            response = chain(prompt, st.session_state.memory)

        add_chat("assistant", response)

    close(agent)
    return

def call_rag(agent):
    if agent == "Diet Plan":
        add_chat("assistant", "Hang in there! We are finalising report!")

        prompt = f"Give me a diet plan for a person who is on a {st.session_state.diet_plan_preference} diet and has a taste for {st.session_state.diet_plan_cuisine} food. The person has a goal in mind, as he puts it: {st.session_state.diet_plan_goal}. The person has {st.session_state.diet_plan_num_meals} meals a day. Keep in mind this person has a few health conditions: {st.session_state.diet_plan_conditions}."
        response = rag_response(prompt)

        add_chat("assistant", response)
    if agent == "Exercise Plan":
        add_chat("assistant", "Hang in there! We are finalising report!")

        prompt = f"You are a personal physical trainer. Give me a exercise plan to follow for each week for a person who wants to {st.session_state['exercise_plan_goal']}, who currently leads a {st.session_state['exercise_plan_activity_level']} lifestyle. They will be able to dedicate {st.session_state['exercise_plan_time_availability']} per day and has {st.session_state['exercise_plan_equip_access']} equipment access. They prefer workout type to be {st.session_state['exercise_plan_workout_type']}. Keep in mind the person has medical conditions: {st.session_state['exercise_plan_medical_cond']}"
        response = rag_response(prompt)

        add_chat("assistant", response)
    close(agent)
    return

def abort():
    add_chat("user", "Abort")
    add_chat("assistant", "Aborting...")
    flush_states()
    st.rerun()
    menu()
    return

def DietPlan():

    """
    Questions:
    - preference
    - goal
    - cuisine
    - num_meals
    - conditions
    """

    def summary():
        add_chat("assistant", f"""
                Please look at the details you have entered:\n
                **Diet Preference:** {st.session_state["diet_plan_preference"]}\n
                **Goal:** {st.session_state["diet_plan_goal"]} \n
                **Cuisine:** {st.session_state["diet_plan_cuisine"]} \n
                **Number of Meals:** {st.session_state["diet_plan_num_meals"]} \n
                **Conditions:** {st.session_state["diet_plan_conditions"]}
                """)
        add_chat("assistant", "Would you like us to proceed?")
        return

    questions_dict = {
        "preference":{
            "options": ["Vegetarian \U0001F966", "Non Vegetarian \U0001F357", "Vegan \U0001F951", "Keto \U0001F95A"],
            "question": "Please share your meal preference with us."
        },
        "goal":{
            "options": ["Build muscles \U0001F4AA", "Lose weight \U0001F4A6", "Gain weight \U0001F3CB", "General Health \U0001F3C3"],
            "question": "Please share your goal with us."
        },
        "cuisine":{
            "options": ["Punjabi", "Gujarati", "Marathi", "Bengali"],
            "question": "Please share your preferred cuisine with us."
        },
        "num_meals":{
            "options": ["1", "2", "3"],
            "question": "Please share the number of meals per day (Enter a number)."
        },
        "conditions":{
            "options": ["Diabetes", "High Blood Sugar", "Heart Diseases"],
            "question": "Please share any pre-existing health conditions you may have."
        },
    }

    add_question(questions_dict[diet_plan_list[0]]["options"],\
                    questions_dict[diet_plan_list[0]]["question"],\
                    f"diet_plan_{diet_plan_list[0]}",\
                    f"diet_plan_{diet_plan_list[0]}_prompt",\
                    f"diet_plan_{diet_plan_list[0]}_confirm"
    )

    for i in range(1, len(diet_plan_list)):
        if st.session_state[f"diet_plan_{diet_plan_list[i - 1]}_confirm"] and not st.session_state[f"diet_plan_{diet_plan_list[i]}_confirm"]:
            add_question(questions_dict[diet_plan_list[i]]["options"],\
                            questions_dict[diet_plan_list[i]]["question"],\
                            f"diet_plan_{diet_plan_list[i]}",\
                            f"diet_plan_{diet_plan_list[i]}_prompt",\
                            f"diet_plan_{diet_plan_list[i]}_confirm"
            )

    if st.session_state[f"diet_plan_{diet_plan_list[len(diet_plan_list) - 1]}_confirm"]:
        if not st.session_state["diet_plan_summary"]:
            summary()
            st.session_state["diet_plan_summary"] = True
        _, proceed, _, not_proceed, _ = st.columns(5)
        temp = False
        with proceed:
            if st.button("Proceed", use_container_width=True):
                temp = True
        with not_proceed:
            if st.button("Abort", type = "primary", use_container_width=True):
                abort()
        if temp:
            # call_rag("Diet Plan")
            call_ai("Diet Plan")
    return

def SummaryReport():
    def extract_text_from_pdf(file):
        text = ""
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text
    
    if not st.session_state["summary_report_upload"]:
        uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])
        if uploaded_file is not None:
            st.session_state["summary_report_text"] = extract_text_from_pdf(uploaded_file)
            # add_chat("assistant", st.session_state["summary_report_text"])
            st.session_state["summary_report_upload"] = True
        else:
            st.info("Please upload a PDF file.")

    if st.session_state["summary_report_upload"]:
        print(st.session_state["summary_report_text"])
        _, proceed, _, not_proceed, _ = st.columns(5)
        temp = False
        with proceed:
            if st.button("Proceed", use_container_width=True):
                temp = True
        with not_proceed:
            if st.button("Abort", type = "primary", use_container_width=True):
                abort()
        if temp:
            call_ai("Summary Report")
    return

def ExercisePlan():

    """
    Questions:
    - goal
    - activity_level
    - time availability
    - access to gym / other equipment
    - preferred workout type
    - medical conditions
    """

    def summary():
        add_chat("assistant", f"""
                Please look at the details you have entered:\n
                **Goal:** {st.session_state["exercise_plan_goal"]}\n
                **Medical Conditions:** {st.session_state["exercise_plan_medical_cond"]} \n
                **Activity Level:** {st.session_state["exercise_plan_activity_level"]} \n
                **Time Availability:** {st.session_state["exercise_plan_time_availability"]} \n
                **Access to Gym Equipment:** {st.session_state["exercise_plan_equip_access"]} \n
                **Preferred Workout Type:** {st.session_state["exercise_plan_workout_type"]}
                """)
        add_chat("assistant", "Would you like us to proceed?")
        return

    questions_dict = {
        "goal":{
            "options": ["Build muscles \U0001F4AA", "Lose weight \U0001F4A6", "Gain weight \U0001F3CB", "General Health \U0001F3C3"],
            "question": "Please share your goal with us."
        },
        "activity_level":{
            "options": ["Sedentary", "Lightly active", "Moderately active", "Very active"],
            "question": "How active are you currently?"
        },
        "time_availability":{
            "options": ["15 - 30 mins", "30 - 45 mins", "1 hr or more"],
            "question": "How much time can you dedicate to exercise each day?"
        },
        "equip_access":{
            "options": ["Gym Access", "Home Gym", "No Equipment"],
            "question": "Do you have access to any equipment?"
        },
        "workout_type":{
            "options": ["Strength Training", "Cardio", "Yoga", "Sports"],
            "question": "What type of exercises do you enjoy (or are willing to try)? You can choose more than one."
        },
        "medical_cond":{
            "options": ["Diabetes", "High Blood Sugar", "Heart Diseases"],
            "question": "Do you have any injuries, medical conditions, or physical limitations I should know about?"
        },
    }

    add_question(questions_dict[exercise_plan_list[0]]["options"],\
                    questions_dict[exercise_plan_list[0]]["question"],\
                    f"exercise_plan_{exercise_plan_list[0]}",\
                    f"exercise_plan_{exercise_plan_list[0]}_prompt",\
                    f"exercise_plan_{exercise_plan_list[0]}_confirm"
    )

    for i in range(1, len(exercise_plan_list)):
        if st.session_state[f"exercise_plan_{exercise_plan_list[i - 1]}_confirm"] and not st.session_state[f"exercise_plan_{exercise_plan_list[i]}_confirm"]:
            add_question(questions_dict[exercise_plan_list[i]]["options"],\
                            questions_dict[exercise_plan_list[i]]["question"],\
                            f"exercise_plan_{exercise_plan_list[i]}",\
                            f"exercise_plan_{exercise_plan_list[i]}_prompt",\
                            f"exercise_plan_{exercise_plan_list[i]}_confirm"
            )

    if st.session_state[f"exercise_plan_{exercise_plan_list[len(exercise_plan_list) - 1]}_confirm"]:
        if not st.session_state["exercise_plan_summary"]:
            summary()
            st.session_state["exercise_plan_summary"] = True
        _, proceed, _, not_proceed, _ = st.columns(5)
        temp = False
        with proceed:
            if st.button("Proceed", use_container_width=True):
                temp = True
        with not_proceed:
            if st.button("Abort", type = "primary", use_container_width=True):
                abort()
        if temp:
            # call_rag("Exercise Plan")
            call_ai("Exercise Plan")
    return

def SymptomChecker():

    """
    Questions:
    - symptom
    - time
    - severity
    - location
    - triggers
    - medical conditions
    - pattern
    - relief
    - gender
    """

    def summary():
        add_chat("assistant", f"""
                Please look at the details you have entered:\n
                **Symptom:** {st.session_state["symptom_checker_symptom"]}\n
                **Gender:** {st.session_state["symptom_checker_gender"]}\n
                **Medical History:** {st.session_state["symptom_checker_medical_cond"]} \n
                **Onset Time:** {st.session_state["symptom_checker_time"]}\n
                **Severity:** {st.session_state["symptom_checker_severity"]}\n
                **Triggers:** {st.session_state["symptom_checker_triggers"]}\n
                **Patterns:** {st.session_state["symptom_checker_pattern"]}\n
                **Relieving Factors:** {st.session_state["symptom_checker_relief"]}\n
                **Pattern:** {st.session_state["symptom_checker_pattern"]}\n
                """)
        add_chat("assistant", "Would you like us to proceed?")
        return

    questions_dict = {
        "symptom":{
            "options": ["Headache", "Stomach Ache", "Cough and Cold", "Fatigue", "Dizziness"],
            "question": "Can you tell me your main symptom or what’s bothering you?"
        },
        "gender":{
            "options": ["Male", "Female", "Prefer not to say"],
            "question": "If you’d like, you can also share your gender. Some health issues vary by gender."
        },
        "medical_cond":{
            "options": ["Asthma", "High Blood Sugar", "Heart Diseases", "Allergies"],
            "question": "Do you have any existing medical conditions that might be relevant?"
        },
        "time":{
            "options": ["1 day before", "less than a week before", "more than a week before"],
            "question": "When did your symptoms start?"
        },
        "severity":{
            "options": ["Mild", "Moderate", "Severe", "Emergency"],
            "question": "How severe are your symptoms?"
        },
        "location":{
            "options": ["Head","Chest", "Stomach", "Throat / Nose", "Skin"],
            "question": "Where do you feel the symptoms? You can choose multiple if needed."
        },
        "triggers":{
            "options": ["Contact with someone sick", "Change in environment", "Medications", "Injury"],
            "question": "Have you recently experienced any of the following?"
        },
        "pattern":{
            "options": ["Constant", "Intermittent"],
            "question": "Are the symptoms constant or do they come and go?"
        },
        "relief":{
            "options": ["Rest improves it", "Movement or exertion worsens it", "Stomach", "Medications help (e.g., painkillers)", "Nothing seems to help"],
            "question": "What makes the symptoms better or worse?"
        },
    }

    add_question(questions_dict[symptom_checker_list[0]]["options"],\
                    questions_dict[symptom_checker_list[0]]["question"],\
                    f"symptom_checker_{symptom_checker_list[0]}",\
                    f"symptom_checker_{symptom_checker_list[0]}_prompt",\
                    f"symptom_checker_{symptom_checker_list[0]}_confirm"
    )

    for i in range(1, len(symptom_checker_list)):
        if st.session_state[f"symptom_checker_{symptom_checker_list[i - 1]}_confirm"] and not st.session_state[f"symptom_checker_{symptom_checker_list[i]}_confirm"]:
            add_question(questions_dict[symptom_checker_list[i]]["options"],\
                            questions_dict[symptom_checker_list[i]]["question"],\
                            f"symptom_checker_{symptom_checker_list[i]}",\
                            f"symptom_checker_{symptom_checker_list[i]}_prompt",\
                            f"symptom_checker_{symptom_checker_list[i]}_confirm"
            )

    if st.session_state[f"symptom_checker_{symptom_checker_list[len(symptom_checker_list) - 1]}_confirm"]:
        if not st.session_state["symptom_checker_summary"]:
            summary()
            st.session_state["symptom_checker_summary"] = True
        _, proceed, _, not_proceed, _ = st.columns(5)
        temp = False
        with proceed:
            if st.button("Proceed", use_container_width=True):
                temp = True
        with not_proceed:
            if st.button("Abort", type = "primary", use_container_width=True):
                abort()
        if temp:
            call_ai("Symptom Checker")
    return

def GenWellBeing():
    def summary():
        add_chat("assistant", f"""
                Please review the details you've entered about your well-being:\n
                **Overall Well-Being:** {st.session_state["gen_wellbeing_overall_wellbeing"]}\n
                **Physical Health:** {st.session_state["gen_wellbeing_physical_health"]}\n
                **Sleep Duration:** {st.session_state["gen_wellbeing_sleep"]}\n
                **Exercise Frequency:** {st.session_state["gen_wellbeing_exercise_frequency"]}\n
                **Stress Level:** {st.session_state["gen_wellbeing_stress_level"]}\n
                **Emotional Well-Being:** {st.session_state["gen_wellbeing_emotional_wellbeing"]}\n
                **Social Interaction:** {st.session_state["gen_wellbeing_social_interaction"]}\n
                **Mindfulness Practices:** {st.session_state["gen_wellbeing_mindfulness_practices"]}\n
                **Diet Habits:** {st.session_state["gen_wellbeing_diet_habits"]}\n
                **Hydration Level:** {st.session_state["gen_wellbeing_hydration"]}\n
                **Life Goals:** {st.session_state["gen_wellbeing_life_goals"]}\n
                **Main Challenges:** {st.session_state["gen_wellbeing_challenges"]}\n
                **Improvement Area:** {st.session_state["gen_wellbeing_improvement_area"]}\n
                """)
        add_chat("assistant", "Would you like us to proceed?")
        return

    questions_dict = {
        "overall_wellbeing": {
            "options": ["1 - Poor", "2", "3 - Fair", "4", "5 - Excellent"],
            "question": "On a scale of 1-5, how would you rate your overall well-being right now?"
        },
        "physical_health": {
            "options": ["Good Energy", "Feeling Tired", "Minor Pain", "Chronic Pain", "Other"],
            "question": "How would you describe your current physical health or energy level?"
        },
        "sleep": {
            "options": ["<5 hr", "5-6 hr", "7-8 hr", ">8 hr", "Varies"],
            "question": "How many hours do you usually sleep per night?"
        },
        "exercise_frequency": {
            "options": ["Daily", "A few times a week", "Rarely", "Never"],
            "question": "How often do you engage in physical activity or exercise?"
        },
        "stress_level": {
            "options": ["Low", "Moderate", "High", "Very High"],
            "question": "How would you rate your current stress level?"
        },
        "emotional_wellbeing": {
            "options": ["Happy", "Content", "Anxious", "Sad", "Stressed", "Angry"],
            "question": "How are you feeling emotionally right now? You can pick more than one option if needed."
        },
        "social_interaction": {
            "options": ["Daily", "A few times a week", "Rarely", "Prefer to be alone"],
            "question": "How often do you engage in social activities or spend time with others?"
        },
        "mindfulness_practices": {
            "options": ["Daily", "Occasionally", "Rarely", "Never"],
            "question": "Do you practice any relaxation techniques or mindfulness activities, such as meditation?"
        },
        "diet_habits": {
            "options": ["Very Healthy", "Balanced", "Needs Improvement", "Poor"],
            "question": "How would you describe your eating habits?"
        },
        "hydration": {
            "options": ["Very Hydrated", "Somewhat Hydrated", "Not Enough Water"],
            "question": "How well do you keep yourself hydrated throughout the day?"
        },
        "life_goals": {
            "options": ["Yes, I have clear goals", "Yes, but struggling to reach them", "Not sure", "No goals at the moment"],
            "question": "Do you currently have any life or personal goals that you're working towards?"
        },
        "challenges": {
            "options": ["Work/School", "Relationships", "Health", "Finances", "Other"],
            "question": "What are the main challenges affecting your well-being right now?"
        },
        "improvement_area": {
            "options": ["Physical Health", "Mental Health", "Social Life", "Diet", "Sleep", "Exercise", "Stress Management", "Other"],
            "question": "Is there a specific area of your well-being you’d like to improve?"
        }
    }

    # Initial question display
    add_question(questions_dict[gen_wellbeing_list[0]]["options"],\
                    questions_dict[gen_wellbeing_list[0]]["question"],\
                    f"gen_wellbeing_{gen_wellbeing_list[0]}",\
                    f"gen_wellbeing_{gen_wellbeing_list[0]}_prompt",\
                    f"gen_wellbeing_{gen_wellbeing_list[0]}_confirm"
    )

    # Loop through questions and display based on confirmation
    for i in range(1, len(gen_wellbeing_list)):
        if st.session_state[f"gen_wellbeing_{gen_wellbeing_list[i - 1]}_confirm"] and not st.session_state[f"gen_wellbeing_{gen_wellbeing_list[i]}_confirm"]:
            add_question(questions_dict[gen_wellbeing_list[i]]["options"],\
                            questions_dict[gen_wellbeing_list[i]]["question"],\
                            f"gen_wellbeing_{gen_wellbeing_list[i]}",\
                            f"gen_wellbeing_{gen_wellbeing_list[i]}_prompt",\
                            f"gen_wellbeing_{gen_wellbeing_list[i]}_confirm"
            )

    # Display summary when all questions are answered
    if st.session_state[f"gen_wellbeing_{gen_wellbeing_list[len(gen_wellbeing_list) - 1]}_confirm"]:
        if not st.session_state["gen_wellbeing_summary"]:
            summary()
            st.session_state["gen_wellbeing_summary"] = True
        _, proceed, _, not_proceed, _ = st.columns(5)
        temp = False
        with proceed:
            if st.button("Proceed", use_container_width=True):
                temp = True
        with not_proceed:
            if st.button("Abort", type="primary", use_container_width=True):
                abort()
        if temp:
            call_ai("General Well Being")
    return

def BehavioralNudgeRecommender():
    def summary():
        add_chat("assistant", f"""
            Here’s a summary of your responses:\n
            **Goal Type:** {st.session_state["behavioral_nudge_goal_type"]}\n
            **Current Habits:** {st.session_state["behavioral_nudge_current_habits"]}\n
            **Motivation Level:** {st.session_state["behavioral_nudge_motivation_level"]}\n
            **Barriers:** {st.session_state["behavioral_nudge_barriers"]}\n
            **Support Needed:** {st.session_state["behavioral_nudge_support_needed"]}\n
            **Nudge Frequency:** {st.session_state["behavioral_nudge_nudge_frequency"]}\n
            **Past Strategies:** {st.session_state["behavioral_nudge_past_strategies"]}\n
            **Commitment Level:** {st.session_state["behavioral_nudge_commitment_level"]}\n
        """)
        add_chat("assistant", "Would you like to proceed with this information?")
        return


    questions_dict = {
        "goal_type": {
            "options": ["Physical Activity", "Healthy Eating", "Stress Management", "Productivity", "Sleep Improvement"],
            "question": "What area would you like to focus on for a behavioral nudge?"
        },
        "current_habits": {
            "options": ["Inconsistent routines", "Moderately consistent", "Highly consistent"],
            "question": "How would you describe your current habits in this area?"
        },
        "motivation_level": {
            "options": ["Low", "Moderate", "High"],
            "question": "How motivated are you to make changes in this area?"
        },
        "barriers": {
            "options": ["Time constraints", "Lack of knowledge", "Low motivation", "Social factors", "Other"],
            "question": "What are the main barriers you face?"
        },
        "support_needed": {
            "options": ["Reminders", "Encouragement", "Information/Guidance", "Tracking tools"],
            "question": "What kind of support do you think would be helpful?"
        },
        "nudge_frequency": {
            "options": ["Daily", "Weekly", "Monthly"],
            "question": "How frequently would you like to receive nudges?"
        },
        "past_strategies": {
            "options": ["Reminders", "Reward systems", "Habit tracking", "Accountability partner", "None"],
            "question": "Have you tried any of these strategies before?"
        },
        "commitment_level": {
            "options": ["Just exploring", "Committed to try", "Highly committed"],
            "question": "How committed do you feel to working on this goal?"
        },
    }


    add_question(questions_dict[behavioral_nudge_list[0]]["options"],\
                    questions_dict[behavioral_nudge_list[0]]["question"],\
                    f"behavioral_nudge_{behavioral_nudge_list[0]}",\
                    f"behavioral_nudge_{behavioral_nudge_list[0]}_prompt",\
                    f"behavioral_nudge_{behavioral_nudge_list[0]}_confirm"
    )

    for i in range(1, len(behavioral_nudge_list)):
        if st.session_state[f"behavioral_nudge_{behavioral_nudge_list[i - 1]}_confirm"] and not st.session_state[f"behavioral_nudge_{behavioral_nudge_list[i]}_confirm"]:
            add_question(questions_dict[behavioral_nudge_list[i]]["options"],\
                            questions_dict[behavioral_nudge_list[i]]["question"],\
                            f"behavioral_nudge_{behavioral_nudge_list[i]}",\
                            f"behavioral_nudge_{behavioral_nudge_list[i]}_prompt",\
                            f"behavioral_nudge_{behavioral_nudge_list[i]}_confirm"
            )

    if st.session_state[f"behavioral_nudge_{behavioral_nudge_list[len(behavioral_nudge_list) - 1]}_confirm"]:
        if not st.session_state["behavioral_nudge_summary"]:
            summary()
            st.session_state["behavioral_nudge_summary"] = True
        _, proceed, _, not_proceed, _ = st.columns(5)
        temp = False
        with proceed:
            if st.button("Proceed", use_container_width=True):
                temp = True
        with not_proceed:
            if st.button("Abort", type = "primary", use_container_width=True):
                abort()
        if temp:
            call_ai("Behavioral Nudge Recommender")
    return

menu()

st.session_state.prompt = st.chat_input("Chat with our bot! Type 'abort' to abort session")

if st.session_state.prompt == "abort":
    abort()

if pre_made == "Diet Plan" or (st.session_state.pre_made == "Diet Plan" and not pre_made):
    st.session_state.prompt_to_ai = False
    if st.session_state.pre_made != "Diet Plan":
        add_chat("assistant", "Please share a few information with us.")
        add_chat("assistant", "Feel free to type in the chat, if the options don't describe you well :smile:")
        st.session_state.pre_made = "Diet Plan"
    DietPlan()

elif pre_made == "Exercise Plan" or (st.session_state.pre_made == "Exercise Plan" and not pre_made):
    if st.session_state.pre_made != "Exercise Plan":
        add_chat("assistant", "Hi! I’m your fitness assistant. Let’s create a personalized workout plan for you! 🎯 Are you ready to begin?")
        st.session_state.pre_made = "Exercise Plan"
    ExercisePlan()

elif pre_made == "Summary Report" or (st.session_state.pre_made == "Summary Report" and not pre_made):
    st.session_state.prompt_to_ai = False
    if st.session_state.pre_made != "Summary Report":
        add_chat("assistant", "Please share the medical report with us.")
        st.session_state.pre_made = "Summary Report"
    SummaryReport()
        
elif pre_made == "Symptom Checker" or (st.session_state.pre_made == "Symptom Checker" and not pre_made):
    st.session_state.prompt_to_ai = False
    if st.session_state.pre_made != "Symptom Checker":
        add_chat("assistant", "Hi! I’m here to help you figure out what might be causing your symptoms. I am not a doctor, but I can guide you toward useful advice. 😊 Let's get started")
        st.session_state.pre_made = "Symptom Checker"
    SymptomChecker()

elif pre_made == "General Well Being" or (st.session_state.pre_made == "General Well Being" and not pre_made):
    st.session_state.prompt_to_ai = False
    if st.session_state.pre_made != "General Well Being":
        add_chat("assistant", "Hello! I’m here to help you assess and improve your overall well-being. 😊 Let's explore how you're feeling and identify areas where you can thrive!")
        st.session_state.pre_made = "General Well Being"
    GenWellBeing()

elif pre_made == "Behavioral Nudge Recommender" or (st.session_state.pre_made == "Behavioral Nudge Recommender" and not pre_made):
    st.session_state.prompt_to_ai = False
    if st.session_state.pre_made != "Behavioral Nudge Recommender":
        add_chat("assistant", "Hi! I’m here to help you build new habits with some tailored nudge recommendations. Let’s see how we can make it easier to achieve your goals! 😊")
        st.session_state.pre_made = "Behavioral Nudge Recommender"
    BehavioralNudgeRecommender()

elif st.session_state.prompt:
    add_chat("user", st.session_state.prompt)
    if st.session_state.prompt_to_ai:
        response = chain(st.session_state.prompt, st.session_state.memory)

        add_chat("assistant", response)
else:
    pass
