import os
import getpass

import json
import requests

class AiClient:
  def __init__(self, api_endpoint, api_key, default_model):
    self.api_endpoint = api_endpoint
    self.api_key = api_key
    self.default_model = default_model

  def call_with_prompt(self, prompt, system_prompt="", model=None):
    headers = {
        "Authorization": f"Bearer {self.api_key}",
        "Content-Type": "application/json",
    }
    payload = json.dumps({
        "model": model if model else self.default_model,
        "messages": [
           {"role": "system", "content": "you are a customer service agent who is looking to solve challenges experienced by customers, so you have to always give responses that alleviate the pains and worries of the customers"},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.3,
    })
    try:
      response = requests.post(
          url=self.api_endpoint,
          headers=headers,
          data=payload,
      )
      response.raise_for_status()
      return response.json()["choices"][0]["message"]["content"].strip()
    except requests.exceptions.RequestException as e:
      print(f"Error: {e}")
      return None

openrouter_api = "https://openrouter.ai/api/v1/chat/completions"
openrouter_key= os.getenv("OPENROUTER_API_KEY")
opnrtr = AiClient(openrouter_api, openrouter_key, "minimax/minimax-m2:free")
    
def interpretation_prompt(customer_message):
   prompt1 = f"""
    Your task is to carefully read the customer's message and provide a structured interpretation, 
    customer intent detection and emotional analysis.
    From the customer message given below, identify and explain the following:

    1. **Main Intent** – What is the customer trying to achieve, request, or report?
   (Examples: request for help, complaint about service, question about a product, feedback, etc.)

    2. **Underlying Reason or Cause** – Why is the customer reaching out?
   (What event, issue, or situation triggered their message?)

    3. **Emotional Tone** – What emotion is expressed in the message, if any?
   (Examples: frustrated, confused, polite, urgent, angry, grateful, neutral)

    4. **Urgency Level** – How quickly does the issue appear to need attention?
   Choose one: **Low / Medium / High**

    Customer message:
    ```
    {customer_message}
    ````
    """
   interpretation = opnrtr.call_with_prompt(prompt1,)
   print(interpretation)
   return interpretation

def map_query_to_categories_prompt(interpretation):
   prompt2 = f"""
    Your task is to analyze the interpretation of a customer's message and map it to one or more predefined categories.

    Carefully read the interpretation provided below and determine which category or categories best describe the customer's issue or request.

    When selecting categories, follow these guidelines:
    - Only choose from the provided list — do not invent new categories.
    - If the issue fits multiple categories, list all that apply.
    - Be sure to justify your classification with short and concise reasoning.

    Predefined Categories:
    1. Account Opening  
    2. Billing Issue  
    3. Account Access  
    4. Transaction Inquiry  
    5. Card Services  
    6. Account Statement  
    7. Loan Inquiry  
    8. General Information  

    Interpretation of Customer Message:
    ```
    {interpretation}
    ```
    Return your answer in this format:
    **Categories:** [List of matching categories]  
    **Reasoning:** [Brief explanation of why these categories apply]
    """
   
   response = opnrtr.call_with_prompt(prompt2,)
   classifications = response
   print(classifications)
   return classifications
    
def select_best_category_prompt(possible_categories,customer_query):
    prompt3 = f"""
    you are to analyse the customer message and possible categories given below to select the category that
    best qualifies the customers message in order to help solve the customer complain.
    only one category should be selected and with concise reasons
    Customer message:
    ```
    {customer_query}
    ````
    Possible categories:
    ```
    {possible_categories}
    ````
    """
    response = opnrtr.call_with_prompt(prompt3,)
    best_category = response
    print(best_category)
    return best_category

def get_additional_info_prompt(best_category, customer_query):
   prompt4 = f"""
    A customer sent in a complaint and we have categorized the message as given below. 
    Kindly extract additional details given in the complaint that could be helpful in
    resolving the customer complain.

    Complaint:
    ```
    {customer_query}
    ````
    Category:
    ```
    {best_category}
    ````
    """
   response = opnrtr.call_with_prompt(prompt4,)
   needed_information= response
   print(needed_information)
   return needed_information
    
def get_short_response_prompt(additional_info,best_category,interpretation):
   prompt5 = f"""
    based on the additional info and the customers complaint catgory given below. Generate a clear but summarized response
    suitable for the complain, also consider the percieved customer urgency in the interpretation given below.
      Also consider redirecting or reassigning task to other staffs in another department
    for quick resolution of complaint. ensure you are nice, concised and professional in your response

    additional information:
    ```
    {additional_info}
    ````
    Category:
    ```
    {best_category}
    ````
    Interpretation:
    ```
    {interpretation}
    ````
    """
   response = opnrtr.call_with_prompt(prompt5,)
   short_response= response
   print (short_response)
   return short_response

def run_prompt_chain(customer_query):
    interpretation_result= interpretation_prompt(customer_query)   
    if interpretation_result:
       mapping_result=map_query_to_categories_prompt(interpretation_result)
       if mapping_result:
          best_category= select_best_category_prompt(mapping_result,customer_query)
          if best_category:
             addtional_info=get_additional_info_prompt(best_category,customer_query)
             if addtional_info:
                short_response= get_short_response_prompt(addtional_info,best_category, interpretation_result)
    return [
       interpretation_result,mapping_result,best_category,addtional_info,short_response
    ]
             
             
          

def main():
    try:
        customer_query = input("Enter your prompt: ")
        returned_list=run_prompt_chain(customer_query)
        print(returned_list)
        
    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()

   