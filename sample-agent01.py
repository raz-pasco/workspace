# import namespace
from openai import OpenAI

def main(): 

     try:
         # Configuration settings 
         endpoint = "https://local/openai"
         key = "key123"
         model_name = "local-llm"

         # Initialize the OpenAI client
         openai_client = OpenAI(
             base_url=endpoint,
             api_key=key
         )
            
         # Loop until the user wants to quit
         while True:
             input_text = input('\nEnter a prompt (or type "quit" to exit): ')
             if input_text.lower() == "quit":
                 print("Goodbye!")
                 break
             if len(input_text) == 0:
                 print("Please enter a prompt.")
                 continue

             # Get a response
             response = openai_client.responses.create(
                         model=model_name,
                         instructions="You are an expert in the history of computing and AI. You provide concise responses.",
                         input=input_text
             )
             print(response.output_text)
                

     except Exception as ex:
         print(ex)

if __name__ == '__main__': 
     main()