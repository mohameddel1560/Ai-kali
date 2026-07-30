import subprocess
import requests
import json
import sys

def ask_ai(prompt):
    url = "http://localhost:11434/api/generate"
    data = {
        "model": "llama3",
        "prompt": prompt,
        "stream": False
    }
    try:
        response = requests.post(url, json=data)
        return response.json().get('response', '')
    except Exception as e:
        return f"Error connecting to Ollama: {e}"

def run_cmd(command):
    print(f"\n[+] Executing: {command}")
    process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stdout, stderr = process.communicate()
    return stdout + stderr

def main():
    print("========================================")
    print("      Kali AI Autonomous Assistant      ")
    print("========================================")
    
    goal = input("\n[?] ما هو هدفك اليوم؟ (مثال: فحص الشبكات المتاحة حولنا)\n> ")
    
    system_prompt = f"""
    You are a cybersecurity automation assistant on Kali Linux.
    User goal: {goal}
    Output ONLY the exact Bash command to run first. No explanation, no markdown, no quotes.
    """
    
    cmd = ask_ai(system_prompt).strip()
    
    while True:
        print(f"\n[AI Suggested Command]: {cmd}")
        choice = input("هل تريد تنفيذ هذا الأمر؟ (y/n/exit): ").lower()
        
        if choice == 'y':
            output = run_cmd(cmd)
            print("\n--- Output ---")
            print(output[:1500])
            
            next_prompt = f"""
            Goal: {goal}
            Executed command: {cmd}
            Output result:
            {output}
            
            Analyze the result. 
            If there is an error, output the corrected bash command ONLY.
            If succeeded, output the next bash command ONLY.
            If you need input from user (like choosing a target number), reply starting with 'ASK: <your question>'.
            """
            ai_resp = ask_ai(next_prompt).strip()
            
            if ai_resp.startswith("ASK:"):
                user_ans = input(f"\n[AI Question]: {ai_resp.replace('ASK:', '')}\n> ")
                goal += f" | User choice: {user_ans}"
                cmd = ask_ai(f"Goal is now: {goal}. Output the next bash command ONLY.").strip()
            else:
                cmd = ai_resp
                
        elif choice == 'n':
            cmd = input("أدخل الأمر الذي تفضله يدوياً:\n> ")
        else:
            print("إغلاق البرنامج...")
            sys.exit()

if __name__ == "__main__":
    main()
