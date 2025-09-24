import os
from langchain.llms.bedrock import Bedrock
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain_aws import BedrockLLM
import boto3
import json
from dotenv import load_dotenv

load_dotenv()

#.env
# os.environ["AWS_ACCESS_KEY_ID"] = "AWS_ACCESS_KEY_ID"
# os.environ["AWS_SECRET_ACCESS_KEY"] = "AWS_SECRET_ACCESS_KEY"
# os.environ["AWS_DEFAULT_REGION"] = "AWS_DEFAULT_REGION"
# os.environ["KNOWLEDGE_BASE_ID"] = "KNOWLEDGE_BASE_ID"
# os.environ["MODEL_ARN"] = "MODEL_ARN"

bedrock_client = boto3.client('bedrock-agent-runtime', region_name=os.environ["AWS_DEFAULT_REGION"])

###-------For LLM implementation (without proprietary knowledge)-------###
def chat():
    # Create the boto3 client
    llm = BedrockLLM(
        credentials_profile_name = "default", #if running locally replace with: default
        model_id="amazon.titan-text-express-v1",
        model_kwargs={
            "temperature": 0.05,  # Control randomness in responses (0-1)
            "max_tokens": 2048,   # Set maximum tokens for response
            "topP": 0.1,        # Number of highest probability tokens to consider
        },
    )
    return llm

def chat_memory():
  llm = chat()
  memory = ConversationBufferMemory(llm = llm, max_token_limit = 512)
  return memory

def chain(input_text, memory):
  chain_data = ConversationChain(llm = chat(), memory = memory, verbose = True)
  response = chain_data.predict(input = input_text).split("Human:")[0].strip()
  return response

###-------For RAG implementation-------###
def rag_response(query):
    try:
        # Make the RetrieveAndGenerate API call
        response = bedrock_client.retrieve_and_generate(
            input={'text': query},  # Plain text input
            retrieveAndGenerateConfiguration={
                'knowledgeBaseConfiguration': {
                    'knowledgeBaseId': os.environ["KNOWLEDGE_BASE_ID"],  # Replace with your ID
                    'modelArn': os.environ["MODEL_ARN"]
                },
                'type': 'KNOWLEDGE_BASE'
            }
        )
        # Extract the generated response
        generated_answer = response.get('output', 'No response generated')["text"]
        return generated_answer

    except bedrock_client.exceptions.ValidationException as e:
        print(f"ValidationException: {e}")
    except bedrock_client.exceptions.ResourceNotFoundException as e:
        print(f"ResourceNotFoundException: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
