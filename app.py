from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from groq import Groq
import os
load_dotenv()

app = Flask(__name__, 
            template_folder="backend/templates",
            static_folder="backend/static")
CORS(app)


api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("❌ GROQ_API_KEY environment variable is missing!")

print("✅ API KEY loaded successfully")

client = Groq(api_key=api_key)

@app.route('/ask', methods=['POST'])
def ask():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"answer": "Invalid JSON received", "error": True}), 400
        
        query = data.get("query", "").strip()

        if not query:
            return jsonify({"answer": "No query received.", "error": True}), 400

        print(f"Processing query: {query[:100]}...")
        
      
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": query}
                ],
                max_tokens=1024,
                temperature=0.7
            )
            print(f"Groq API Response type: {type(response)}")
            print(f"Groq API Response: {response}")
        except Exception as api_error:
            print(f"GROQ API ERROR: {str(api_error)}")
            print(f"API Error type: {type(api_error).__name__}")
            import traceback
            traceback.print_exc()
            return jsonify({
                "answer": f"Groq API Error: {str(api_error)}", 
                "error": True
            }), 502

       
        try:
            if not response:
                return jsonify({"answer": "Empty response from Groq API", "error": True}), 502
            
            if not hasattr(response, 'choices') or response.choices is None:
                print(f"ERROR: Response has no 'choices' attribute. Response object: {response}")
                return jsonify({"answer": "Invalid Groq API response structure", "error": True}), 502
            
            if len(response.choices) == 0:
                return jsonify({"answer": "No choices in Groq API response", "error": True}), 502
            
            choice = response.choices[0]
            print(f"Choice object: {choice}")
            
            if not hasattr(choice, 'message'):
                print(f"ERROR: Choice has no 'message' attribute")
                return jsonify({"answer": "Invalid response structure (no message)", "error": True}), 502
            
            message = choice.message
            print(f"Message object: {message}")
            
            if not hasattr(message, 'content'):
                print(f"ERROR: Message has no 'content' attribute")
                return jsonify({"answer": "Invalid response structure (no content)", "error": True}), 502
            
            answer = message.content
            
            if not answer:
                return jsonify({"answer": "Empty content from Groq API", "error": True}), 502
            
            print(f"Success! Answer: {answer[:100]}...")
            return jsonify({"answer": answer, "error": False})

        except AttributeError as attr_error:
            print(f"AttributeError while processing response: {str(attr_error)}")
            import traceback
            traceback.print_exc()
            return jsonify({
                "answer": f"Error accessing response data: {str(attr_error)}", 
                "error": True
            }), 502

    except Exception as e:
        print(f"ERROR in /ask route: {str(e)}")
        print(f"Exception type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        return jsonify({"answer": f"Unexpected error: {str(e)}", "error": True}), 500



@app.route('/')
def home():
    return render_template('index.html')

@app.route('/detect')
def detect():
    return render_template('detect.html')

@app.route('/result')
def result():
    return render_template('result.html')



if __name__ == "__main__":
    app.run(debug=True)