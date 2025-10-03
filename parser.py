import re

def parse_questions(text):
    questions = []
    blocks = re.split(r"(?:Q\d+\.|प्रश्न\s*\d+\.?)", text, flags=re.MULTILINE)

    for block in blocks:
        block = block.strip()
        if not block:
            continue
        try:
            lines = [l.strip() for l in block.split("\n") if l.strip()]
            if not lines:
                continue
                
            question = lines[0]
            options = []
            
            for l in lines[1:]:
                if any(prefix in l for prefix in ["Answer", "उत्तर", "Explanation", "व्याख्या"]):
                    break
                if ")" in l or "।" in l:
                    delimiter = ")" if ")" in l else "।"
                    option_text = l.split(delimiter, 1)[1].strip() if len(l.split(delimiter, 1)) > 1 else ""
                    if option_text:
                        options.append(option_text)
            
            if len(options) < 2:
                print(f"⚠️ Skipping question with insufficient options: {question[:50]}...")
                continue
            
            answer_line = [l for l in lines if "Answer" in l or "उत्तर" in l]
            correct_option_text = answer_line[0].split(":")[1].strip() if answer_line else "A"
            
            explanation_line = [l for l in lines if "Explanation" in l or "व्याख्या" in l]
            explanation = explanation_line[0].split(":", 1)[1].strip() if explanation_line else "No explanation available."
            
            option_map = {"A": 0, "B": 1, "C": 2, "D": 3, "क": 0, "ख": 1, "ग": 2, "घ": 3}
            correct_index = option_map.get(correct_option_text.strip(), 0)
            
            if correct_index >= len(options):
                correct_index = 0
            
            questions.append({
                "question": question,
                "options": options,
                "correct": correct_index,
                "explanation": explanation
            })
        except Exception as e:
            print(f"❌ Error parsing block: {e}")
    
    return questions
