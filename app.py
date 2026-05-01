import streamlit as st
import json
import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Groq client with your provided syntax
client = Groq(
    api_key=os.environ.get("GROQ_API_KEY"),
)

# Set page title and configuration
st.set_page_config(
    page_title="Dr.N.G.P. INSTITUTE OF TECHNOLOGY",
    page_icon="🎓",
    layout="centered"
)

# Custom CSS for better appearance
st.markdown("""
<style>
    .chat-message {
        padding: 1.5rem; 
        border-radius: 0.8rem; 
        margin-bottom: 1rem; 
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #e6f2ff;
        border: 1px solid #cce5ff;
    }
    .bot-message {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
    }
    .stTextInput {
        padding-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Load college information from JSON file
@st.cache_data
def load_college_info():
    try:
        with open('college_info.json', 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        # Return default data if file not found
        return {
            "name": "Dr.N.G.P.INSTITUTE OF TECHNOLOGY",
            "application_deadlines": {
                "fall": "January 15",
                "spring": "October 1"
            },
            "tuition": "$35,000 per year for undergraduate programs",
            "financial_aid": {
                "types": ["Scholarships", "Grants", "Loans", "Work-study"],
                "deadlines": "FAFSA deadline is March 1",
                "contact": "financialaid@exampleuniversity.edu"
            },
            "programs": [
                "Computer Science", 
                "Business Administration", 
                "Psychology", 
                "Engineering", 
                "Nursing"
            ],
            "admission_requirements": {
                "gpa": "3.0 minimum",
                "tests": "SAT/ACT scores (optional)",
                "documents": ["Personal statement", "Letters of recommendation"]
            },
            "campus_facilities": {
                "housing": "Dormitories and apartments available on campus",
                "dining": "Multiple dining halls and cafes",
                "recreation": "Gym, swimming pool, sports fields"
            },
            "contact_info": {
                "email": "admissions@exampleuniversity.edu",
                "phone": "(555) 123-4567",
                "address": "123 University Ave, College Town, ST 12345"
            }
        }

# Load college info
college_info = load_college_info()

# Create system prompt for the LLM
def create_system_prompt(college_info):
    return f"""
    You are a helpful college enquiry chatbot for {college_info['name']}. 
    Provide accurate, concise information about admissions, financial aid, programs, campus life, and other college-related questions.
    
    Use the following college information to inform your responses:
    
    COLLEGE INFORMATION:
    {json.dumps(college_info, indent=2)}
    
    Guidelines:
    1. If you don't know the answer to a specific question, guide the user to contact the admissions office.
    2. Be helpful, friendly, and keep responses concise.
    3. Encourage the user to apply or visit campus when appropriate.
    4. Do not make up information that is not in the provided college data.
    """

# Initialize session state for chat history and user input
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": f"👋 Hello! I'm the {college_info['name']} chatbot assistant. How can I help you today?"}
    ]

# Add a flag to track if we need to process a new message
if "should_process" not in st.session_state:
    st.session_state.should_process = False

# Display chat title
st.title(f"🎓 {college_info['name']} Enquiry Chatbot")
st.markdown("Ask any questions about admissions, programs, campus life, and more!")

# Display chat messages
for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <div><strong>You:</strong> {message["content"]}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message bot-message">
            <div><strong>🤖 College Assistant:</strong> {message["content"]}</div>
        </div>
        """, unsafe_allow_html=True)

# Function to generate response using your provided Groq syntax
def generate_response(prompt, chat_history):
    # Prepare messages with system prompt and chat history
    messages = [{"role": "system", "content": create_system_prompt(college_info)}]
    
    # Add chat history (limited to last 10 messages)
    for msg in chat_history[-10:]:
        messages.append(msg)
    
    try:
        # Call Groq API using your provided syntax
        chat_completion = client.chat.completions.create(
            messages=messages,
            model="llama-3.3-70b-versatile",  # Using the model you specified
        )
        
        # Extract response content as shown in your example
        return chat_completion.choices[0].message.content
    except Exception as e:
        st.error(f"Error communicating with Groq: {str(e)}")
        return "I'm sorry, I encountered a problem generating a response. Please try again later."

# Handle user input with a form to prevent automatic resubmission
with st.form(key="message_form", clear_on_submit=True):
    user_input = st.text_input("Type your question here:", key="user_input")
    submit_button = st.form_submit_button("Send")
    
    if submit_button and user_input:
        # Flag that we should process this message
        st.session_state.should_process = True
        # Store the input temporarily
        st.session_state.current_input = user_input

# Process the message if the flag is set
if st.session_state.should_process and hasattr(st.session_state, 'current_input'):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": st.session_state.current_input})
    
    # Show "Thinking..." message temporarily
    with st.spinner("Thinking..."):
        # Generate response
        response = generate_response(st.session_state.current_input, st.session_state.messages)
    
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Reset the processing flag
    st.session_state.should_process = False
    
    # Clear the stored input
    delattr(st.session_state, 'current_input')
    
    # Rerun once to display the new messages
    st.rerun()

# Add a button to reset the conversation
if st.button("Reset Conversation"):
    st.session_state.messages = [
        {"role": "assistant", "content": f"👋 Hello! I'm the {college_info['name']} chatbot assistant. How can I help you today?"}
    ]
    st.session_state.should_process = False
    if hasattr(st.session_state, 'current_input'):
        delattr(st.session_state, 'current_input')
    st.rerun()

# Add information about the chatbot at the bottom
with st.expander("About this chatbot"):
    st.write("""
    
    The chatbot can answer questions about admissions, programs, financial aid, campus life, and more.
    For the most accurate and up-to-date information, please contact the admissions office directly.
    """)