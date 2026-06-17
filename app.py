import os
import json
import socket
import threading
import webbrowser
import http.server
import socketserver
import shutil
import re

# Import Ollama (as installed in user environment)
try:
    import ollama
    HAS_OLLAMA = True
except ImportError:
    HAS_OLLAMA = False

# Import local Q&A rules
try:
    from qa_data import qa_pairs
    HAS_QA_DATA = True
except ImportError:
    qa_pairs = {}
    HAS_QA_DATA = False

# Check if streamlit is available
try:
    import streamlit as st
    from streamlit.runtime import exists as streamlit_exists
    HAS_STREAMLIT = True
except ImportError:
    HAS_STREAMLIT = False

def is_ollama_running():
    """Check if the local Ollama service is listening on port 11434."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)  # 500ms timeout
        s.connect(('127.0.0.1', 11434))
        s.close()
        return True
    except Exception:
        return False

# ==========================================================================
# ASSET SHUTTLE
# ==========================================================================
def ensure_assets():
    """Copy the generated futuristic college background image into public assets."""
    src_img = r"C:\Users\Shweta\.gemini\antigravity\brain\fbfe99f9-dca8-45d4-86fe-e9e76d9c48a6\futuristic_college_1779353752978.png"
    dst_dir = r"c:\Users\Shweta\OneDrive\Desktop\Chatbot\public\images"
    dst_img = os.path.join(dst_dir, "futuristic_college.png")
    
    # Create public directories if they don't exist
    os.makedirs(dst_dir, exist_ok=True)
    
    # Copy from brain folder
    if os.path.exists(src_img) and not os.path.exists(dst_img):
        try:
            shutil.copy(src_img, dst_img)
            print("[INFO] Copied futuristic background image to public/images.")
        except Exception as e:
            print(f"[WARN] Error copying generated image: {e}")
            
    # Copy fallback image if available
    old_img = r"c:\Users\Shweta\OneDrive\Desktop\Chatbot\images\college.jpg"
    dst_old_img = os.path.join(dst_dir, "college.jpg")
    if os.path.exists(old_img) and not os.path.exists(dst_old_img):
        try:
            shutil.copy(old_img, dst_old_img)
            print("[INFO] Copied college.jpg to public/images.")
        except Exception as e:
            print(f"[WARN] Error copying college.jpg: {e}")

# ==========================================================================
# ENQUIRY SAVER
# ==========================================================================
def save_enquiry(data):
    """Write incoming admission registration details to a local enquiries.json file."""
    enquiries_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "enquiries.json")
    enquiries = []
    
    if os.path.exists(enquiries_file):
        try:
            with open(enquiries_file, "r") as f:
                enquiries = json.load(f)
        except Exception:
            enquiries = []
            
    enquiries.append(data)
    
    try:
        with open(enquiries_file, "w") as f:
            json.dump(enquiries, f, indent=4)
        print(f"[INFO] Enquiry recorded successfully for: {data.get('name')}")
    except Exception as e:
        print(f"[ERROR] Failed to save enquiry: {e}")

# ==========================================================================
# CHATBOT INTELLIGENCE & FALLBACKS
# ==========================================================================
college_info = """
College Name: Trinity Academy of Engineering (TAE), Pune
Principal: Dr. Rupesh J. Patil is the Principal of Trinity Academy of Engineering, Pune.
Departments: Computer Engineering, Information Technology, Mechanical Engineering, Civil Engineering, Electronics & Telecommunication Engineering, Engineering Science, and Department of MCA.
Facilities: Boys and Girls Hostels, Digital Central Library, Modern Labs (IoT, Robotics, CAD-CAM), Gym/Health Club, Sports Grounds (Cricket, Football, Volleyball), 400m Track, Cafeterias, ATM.
Location: Sr. No. 25 & 27, Kondhwa-Saswad Road, Bopdev Ghat, Pune, Maharashtra - 411048.
Admission: Apply online through the college portal.
Hostel: Available for boys and girls.
Fees: Fees depend on the selected course. BCA fee is approx 60,000/yr, MBA approx 1,20,000/yr, BTech approx 95,000/yr.
Placements: Consistent 95% placement rate. Highest package 12 LPA, average package 4.2 LPA. Top companies include Microsoft, Amazon, Google, TCS, Infosys, Wipro, and Capgemini.
Scholarship: Available for merit and reserved category students.
Documents required: 10th marksheet, 12th marksheet, Aadhaar card, passport photo.
"""

STOP_WORDS = {
    'what', 'is', 'the', 'are', 'available', 'for', 'of', 'in', 'at', 'on', 
    'can', 'i', 'you', 'does', 'do', 'how', 'any', 'to', 'here', 'with', 'about',
    'a', 'an', 'and', 'or', 'who', 'whose', 'whom', 'which', 'why', 'where', 'when',
    'was', 'were', 'did', 'has', 'have', 'had', 'been', 'be', 'being', 'as', 'into',
    'through', 'during', 'before', 'after', 'above', 'below', 'us', 'them', 'me',
    'him', 'her', 'my', 'your', 'their', 'our', 'his', 'its', 'there',
    'college', 'academy', 'trinity', 'engineering', 'please', 'get', 'give', 'take',
    'show', 'tell', 'want', 'need', 'provide'
}

GREETINGS_ANSWERS = {
    "hi": "Hello! Welcome to Trinity Academy of Engineering. How can I assist you with your admissions enquiry today?",
    "hello": "Hello! Welcome to Trinity Academy of Engineering. How can I assist you with your admissions enquiry today?",
    "hey": "Hello! Welcome to Trinity Academy of Engineering. How can I assist you with your admissions enquiry today?",
    "greetings": "Greetings! Welcome to Trinity Academy of Engineering. How can I assist you today?",
    "morning": "Good morning! Welcome to Trinity Academy of Engineering. How can I assist you today?",
    "afternoon": "Good afternoon! Welcome to Trinity Academy of Engineering. How can I assist you today?",
    "evening": "Good evening! Welcome to Trinity Academy of Engineering. How can I assist you today?",
    "thanks": "You're very welcome! If you have any other questions about courses, hostels, or admissions, feel free to ask.",
    "thank you": "You're very welcome! If you have any other questions about courses, hostels, or admissions, feel free to ask.",
    "bye": "Goodbye! Thank you for visiting Trinity Academy of Engineering. Have a wonderful day!",
    "exit": "Goodbye! Thank you for visiting Trinity Academy of Engineering. Have a wonderful day!",
    "quit": "Goodbye! Thank you for visiting Trinity Academy of Engineering. Have a wonderful day!",
}

def stem_word(w):
    w = w.lower().strip()
    # Handle common irregular words and plurals in our specific college admissions context
    if w == 'paid':
        return 'pay'
    if w == 'fees':
        return 'fee'
    if w == 'hostels':
        return 'hostel'
    if w == 'placements':
        return 'placement'
    if w == 'scholarships':
        return 'scholarship'
    if w == 'documents':
        return 'document'
    if w == 'courses':
        return 'course'
    if w.endswith('ies'):
        return w[:-3] + 'y'
    if w.endswith('s') and not w.endswith('ss'):
        return w[:-1]
    return w

def is_college_related(text):
    """Check if the question is related to the college or is a generic greeting/courtesy."""
    # Deprecated/kept for compatibility. The main bot now handles all topics robustly.
    return True

def get_fallback_answer(user_input):
    """Provide the fallback Q&A database answer."""
    return get_chatbot_answer(user_input)

def load_html_context():
    """Load and clean index.html to serve as studied ground-truth context for the chatbot."""
    html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public", "index.html")
    if not os.path.exists(html_path):
        return ""
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Simple extraction of text inside index.html to feed to Ollama
        # Remove head, scripts, styles
        content = re.sub(r'<head>.*?</head>', '', content, flags=re.DOTALL)
        content = re.sub(r'<script.*?>.*?</script>', '', content, flags=re.DOTALL)
        content = re.sub(r'<style.*?>.*?</style>', '', content, flags=re.DOTALL)
        
        # Remove HTML tags, leaving clean text content
        clean_text = re.sub(r'<.*?>', ' ', content)
        # Collapse multiple spaces/newlines
        clean_text = re.sub(r'\s+', ' ', clean_text).strip()
        
        # Return cleaned text limited to 4000 chars for prompt efficiency
        return clean_text[:4000]
    except Exception as e:
        print(f"[WARN] Failed to load index.html context: {e}")
        return ""

def get_chatbot_answer(question):
    """
    Deliver exact relevant answers from qa_data.py instantaneously,
    or utilize Ollama Llama 3.2 to study the live index.html context and
    provide professional, natural responses with strict out-of-scope fallbacks.
    """
    user_input_clean = question.lower().strip()
    user_input_clean = re.sub(r'[^\w\s]', '', user_input_clean)
    
    # 1. Check for simple greetings
    words = user_input_clean.split()
    for w in words:
        if w in GREETINGS_ANSWERS:
            return GREETINGS_ANSWERS[w]
            
    # 2. Exact match check (case-insensitive and punctuation-free)
    for q, a in qa_pairs.items():
        q_clean = re.sub(r'[^\w\s]', '', q.lower().strip())
        if q_clean == user_input_clean:
            return a
            
    # 3. Substring check
    best_substring_match = None
    best_substring_len = 0
    for q, a in qa_pairs.items():
        q_clean = re.sub(r'[^\w\s]', '', q.lower().strip())
        if len(user_input_clean) >= 4 and user_input_clean in q_clean:
            if len(q_clean) > best_substring_len:
                best_substring_match = a
                best_substring_len = len(q_clean)
        elif len(q_clean) >= 4 and q_clean in user_input_clean:
            if len(q_clean) > best_substring_len:
                best_substring_match = a
                best_substring_len = len(q_clean)
                
    COURSE_KEYWORDS = {'btech', 'bca', 'mca', 'mba', 'bba', 'diploma', 'bcom', 'ba', 'mcom', 'msc'}
    
    if best_substring_match:
        # Avoid course keyword mismatches in substring matches
        user_courses = {w for w in words if w in COURSE_KEYWORDS}
        matched_q = [q for q, a in qa_pairs.items() if a == best_substring_match][0]
        q_words_sub = {stem_word(w) for w in re.findall(r'\w+', matched_q.lower())}
        matched_courses = q_words_sub.intersection(COURSE_KEYWORDS)
        
        if user_courses and matched_courses and not user_courses.intersection(matched_courses):
            pass
        else:
            return best_substring_match

    # Fallback message
    fallback_msg = (
        "I don't have information about that. Please contact the college for further details at +91 9876543210 or admissions@trinity.edu.in."
    )

    # 4. Check if Ollama is running and available
    if HAS_OLLAMA and is_ollama_running():
        # First, run a quick high-confidence Jaccard match in the database for speed
        best_match = None
        best_score = -1
        best_jaccard = 0
        
        user_words = {stem_word(w) for w in re.findall(r'\w+', user_input_clean)} - STOP_WORDS
        user_courses = user_words.intersection(COURSE_KEYWORDS)
        
        categories = {
            'hostel': {'hostel', 'room', 'mess', 'sharing', 'ac'},
            'fee': {'fee', 'fees', 'structure', 'tuition', 'installment', 'donation', 'discount', 'concession'},
            'placement': {'placement', 'placements', 'package', 'salary', 'lpa', 'partner', 'recruiters', 'recruiter', 'company', 'companies', 'internship', 'internships'},
            'scholarship': {'scholarship', 'scholarships'},
            'document': {'document', 'documents', 'marksheet', 'aadhaar', 'photo', 'photos', 'certificate', 'certificates', 'tc', 'transfer', 'migration'},
            'admission': {'admission', 'admissions', 'apply', 'registration', 'eligibility', 'entrance'},
            'location': {'location', 'located', 'where', 'address', 'pune', 'campus'},
            'principal': {'principal', 'head', 'director', 'patil', 'rupesh', 'ukey', 'auti', 'principal\'s'},
            'cafeteria': {'cafeteria', 'canteen', 'food', 'mess', 'veg', 'non-veg', 'eat', 'meal', 'meals'}
        }
        
        for q, a in qa_pairs.items():
            q_clean = re.sub(r'[^\w\s]', '', q.lower().strip())
            q_words = {stem_word(w) for w in re.findall(r'\w+', q_clean)} - STOP_WORDS
            
            # Course Mismatch check
            q_courses = q_words.intersection(COURSE_KEYWORDS)
            if user_courses and q_courses:
                if not user_courses.intersection(q_courses):
                    continue
                    
            overlap = user_words.intersection(q_words)
            if not overlap:
                continue
                
            score = len(overlap)
            
            # Category alignment check
            for cat_name, cat_terms in categories.items():
                user_has_cat = bool(user_words.intersection(cat_terms))
                q_has_cat = bool(q_words.intersection(cat_terms))
                if user_has_cat and q_has_cat:
                    score += 3.0
                elif user_has_cat != q_has_cat:
                    score -= 3.0
                    
            union = user_words.union(q_words)
            jaccard = len(overlap) / len(union) if union else 0
            score += jaccard * 4.0
            
            if jaccard >= 0.5 and score > best_score:
                best_score = score
                best_match = a
                best_jaccard = jaccard
                
        # If Jaccard similarity is extremely high, respond instantly
        if best_match and best_jaccard >= 0.6:
            return best_match
            
        # Otherwise, ask local Llama model (grounded strictly in cleaned HTML text and Q&A)
        try:
            html_context = load_html_context()
            qa_summary = "\n".join([f"Q: {q}\nA: {a}" for q, a in list(qa_pairs.items())[:20]])
            
            prompt = f"""You are the highly advanced, professional, and friendly AI Admission assistant for Trinity Academy of Engineering, Pune.
Your task is to answer the user's question appropriately and professionally.

You must study and base your answers SOLELY on the official college details extracted from the HTML code and verified Q&A pairs provided below. 
Do not assume or make up any facts outside this studied context.

--- STUDIED COLLEGE CONTEXT (FROM HTML) ---
{html_context}

--- CONFIRMED ADMISSIONS DATABASE ---
{qa_summary}

--- IMPORTANT DIRECTIONS ---
1. Provide only accurate and relevant college-related answers based on the studied details.
2. If the user asks about the principal (Dr. Rupesh J. Patil), location, departments, facilities, fees, courses, placements, etc., carefully analyze the context and provide a believable, complete, and professional answer.
3. NEVER provide unrelated or mismatched answers. E.g. if the user asks about the Principal, do NOT answer with anything about the cafeteria.
4. STRICT FALLBACK RULE: If the user's question is NOT about the college (e.g. "Who is Narendra Modi?", "What is Python?", generic cooking or unrelated programming), or if the information is not present in the provided context, you must respond EXACTLY with:
"I don't have information about that. Please contact the college for further details at +91 9876543210 or admissions@trinity.edu.in."

User Question: {question}
Answer:"""

            response = ollama.chat(
                model="llama3.2:1b",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                options={
                    "temperature": 0.1
                }
            )
            ans = response["message"]["content"].strip()
            if ans:
                return ans
        except Exception as e:
            print(f"[WARN] Ollama generation failed: {e}. Falling back to keyword matcher.")

    # 5. Robust Category-Restricted Keyword Overlap Matcher (Offline Fallback)
    user_words = {stem_word(w) for w in re.findall(r'\w+', user_input_clean)} - STOP_WORDS
    user_courses = user_words.intersection(COURSE_KEYWORDS)
    
    if not user_words:
        return fallback_msg
        
    best_match = None
    best_score = -1
    
    categories = {
        'hostel': {'hostel', 'room', 'mess', 'sharing', 'ac'},
        'fee': {'fee', 'fees', 'structure', 'tuition', 'installment', 'donation', 'discount', 'concession'},
        'placement': {'placement', 'placements', 'package', 'salary', 'lpa', 'partner', 'recruiters', 'recruiter', 'company', 'companies', 'internship', 'internships'},
        'scholarship': {'scholarship', 'scholarships'},
        'document': {'document', 'documents', 'marksheet', 'aadhaar', 'photo', 'photos', 'certificate', 'certificates', 'tc', 'transfer', 'migration'},
        'admission': {'admission', 'admissions', 'apply', 'registration', 'eligibility', 'entrance'},
        'location': {'location', 'located', 'where', 'address', 'pune', 'campus'},
        'principal': {'principal', 'head', 'director', 'patil', 'rupesh', 'ukey', 'auti', 'principal\'s'},
        'cafeteria': {'cafeteria', 'canteen', 'food', 'mess', 'veg', 'non-veg', 'eat', 'meal', 'meals'}
    }
    
    for q, a in qa_pairs.items():
        q_clean = re.sub(r'[^\w\s]', '', q.lower().strip())
        q_words = {stem_word(w) for w in re.findall(r'\w+', q_clean)} - STOP_WORDS
        
        # Course Mismatch check
        q_courses = q_words.intersection(COURSE_KEYWORDS)
        if user_courses and q_courses:
            if not user_courses.intersection(q_courses):
                continue
                
        overlap = user_words.intersection(q_words)
        if not overlap:
            continue
            
        score = len(overlap)
        
        # Category alignment check
        for cat_name, cat_terms in categories.items():
            user_has_cat = bool(user_words.intersection(cat_terms))
            q_has_cat = bool(q_words.intersection(cat_terms))
            if user_has_cat and q_has_cat:
                score += 3.0
            elif user_has_cat != q_has_cat:
                score -= 3.0
                
        union = user_words.union(q_words)
        jaccard = len(overlap) / len(union) if union else 0
        score += jaccard * 4.0
        
        if jaccard < 0.28:
            continue
            
        if score > best_score:
            best_score = score
            best_match = a
            
    if best_score > 0.8:
        return best_match
        
    return fallback_msg

# ==========================================================================
# WEB SERVER ARCHITECTURE
# ==========================================================================
class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        """Map standard GET queries to files in the local 'public/' folder."""
        base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
        
        # Format requested URL to file path
        relative_path = path.lstrip('/')
        # Query parameters cleanup
        relative_path = relative_path.split('?')[0]
        
        if relative_path == "" or relative_path.endswith('/'):
            relative_path += "index.html"
            
        full_path = os.path.join(base_dir, relative_path)
        return full_path

    def do_POST(self):
        """Expose API endpoints for chatbot answers and enquiry processing."""
        if self.path == '/api/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                question = data.get('question', '')
                answer = get_chatbot_answer(question)
                status = 200
            except Exception as e:
                answer = "Error processing query. Please try again."
                status = 500
                print(f"[ERROR] Chat POST error: {e}")
                
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            self.wfile.write(json.dumps({'answer': answer}).encode('utf-8'))
            
        elif self.path == '/api/enquiry':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                save_enquiry(data)
                status = 200
                resp_payload = {'status': 'success'}
            except Exception as e:
                status = 500
                resp_payload = {'status': 'error', 'message': str(e)}
                print(f"[ERROR] Enquiry POST error: {e}")
                
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            self.wfile.write(json.dumps(resp_payload).encode('utf-8'))
        else:
            self.send_error(404, "Endpoint not found")

    def log_message(self, format, *args):
        # Override to suppress standard HTTP logging from cluttering the console
        pass

def find_free_port():
    """Find a random unallocated local port to serve the website."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('', 0))
    port = s.getsockname()[1]
    s.close()
    return port

def run_server(port):
    """Run the server loops endlessly."""
    server_address = ('', port)
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(server_address, CustomHandler) as httpd:
        print(f"[INFO] Server background thread listening on port {port}...")
        httpd.serve_forever()

# ==========================================================================
# RUNTIME DELEGATOR
# ==========================================================================
def start_standalone_server():
    """Serve the website directly and open it in the default browser."""
    port = 8080
    try:
        server_address = ('', port)
        socketserver.ThreadingTCPServer.allow_reuse_address = True
        httpd = socketserver.ThreadingTCPServer(server_address, CustomHandler)
    except OSError:
        # If 8080 is allocated, select random free port
        port = find_free_port()
        server_address = ('', port)
        socketserver.ThreadingTCPServer.allow_reuse_address = True
        httpd = socketserver.ThreadingTCPServer(server_address, CustomHandler)
        
    url = f"http://localhost:{port}"
    print(f"[INFO] Starting standalone college admission portal at: {url}")
    print("[INFO] Press Ctrl+C to terminate.")
    
    # Trigger browser opening
    def open_browser():
        import time
        time.sleep(1)
        webbrowser.open(url)
        
    threading.Thread(target=open_browser, daemon=True).start()
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Shutting down web server.")
        httpd.shutdown()

if __name__ == "__main__":
    ensure_assets()
    
    # Check if running within Streamlit framework
    if HAS_STREAMLIT and streamlit_exists():
        # Setup page configuration
        st.set_page_config(
            page_title="Trinity Academy of Engineering",
            page_icon="🎓",
            layout="wide",
            initial_sidebar_state="collapsed"
        )
        
        # Cache server startup so it runs only ONCE across streamlit reruns
        @st.cache_resource
        def get_cached_port():
            port = find_free_port()
            thread = threading.Thread(target=run_server, args=(port,), daemon=True)
            thread.start()
            return port
            
        port = get_cached_port()
        
        # Inject styling hacks to hide Streamlit frame completely
        st.markdown("""
            <style>
            /* Hide scrollbars and margins on parent Streamlit window */
            html, body, [data-testid="stAppViewContainer"], .main, .stApp {
                overflow: hidden !important;
                margin: 0 !important;
                padding: 0 !important;
                height: 100vh !important;
            }
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            .stAppDeployButton {display: none;}
            div[data-testid="stDecoration"] {display: none;}
            .block-container {
                padding: 0 !important;
                max-width: 100% !important;
                height: 100vh !important;
            }
            [data-testid="stSidebar"] {
                display: none !important;
            }
            iframe {
                position: fixed !important;
                top: 0 !important;
                left: 0 !important;
                width: 100vw !important;
                height: 100vh !important;
                z-index: 999999 !important;
                border: none !important;
                overflow: auto !important;
            }
            </style>
        """, unsafe_allow_html=True)
        
        # Display full screen iframe pointing to local python server with explicit scrolling enabled
        st.markdown(f"""
            <iframe src="http://localhost:{port}" 
                    style="position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; border: none; z-index: 999999; overflow: auto;" 
                    scrolling="yes">
            </iframe>
        """, unsafe_allow_html=True)
        
    else:
        # Standard script execution (python app.py)
        start_standalone_server()
