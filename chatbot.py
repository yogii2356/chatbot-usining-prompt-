import google.generativeai as genai

import gradio as gr




genai.configure(api_key='AIzaSyB4UR9kwtUtEm3Uv4WHHji0R_y6blnI2Fc')
model=genai.GenerativeModel('gemini-2.5-flash')


def get_response(userquestion,history):
  
    prompt = f"""
  you are a hair loss expert and you are going to help the user with their hair loss problem.
    user question: {userquestion}
    user role: 
        ask user their problem response the user with answer
        and suggest user best product based on their problrms , and consult them to avoid those things like
        
        if you are taking any medicin , you have some allergy, you have any medical condition
        you have any hair products used, you have any hair treatments done, you have any family, 
        so you can consult the doctor before using the products.      
    """
    response = model.generate_content([prompt])
    return response.text
# response = get_response("I have hair loss problem. What should I do?")
# print(response)

gr.ChatInterface(
        fn= get_response,
        title=" hair loss assistant",
        type="messages",
        examples=[
            "I have hair loss problem ?",
        
        ]
    ).launch() 
