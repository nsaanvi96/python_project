import random
import re
import json
import os
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

class StudyAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Study Assistant")
        self.root.geometry("800x600")
        
        # Data storage
        self.flashcards = []
        self.study_sessions = []
        
        # Spaced repetition intervals (in days)
        self.intervals = [1, 3, 7, 14, 30]
        
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Create the user interface"""
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tab 1: Add Content
        self.add_tab = ttk.Frame(notebook)
        notebook.add(self.add_tab, text="Add Study Material")
        
        # Tab 2: Review Flashcards
        self.review_tab = ttk.Frame(notebook)
        notebook.add(self.review_tab, text="Review Flashcards")
        
        # Tab 3: Take Quiz
        self.quiz_tab = ttk.Frame(notebook)
        notebook.add(self.quiz_tab, text="Take Quiz")
        
        # Tab 4: Progress
        self.progress_tab = ttk.Frame(notebook)
        notebook.add(self.progress_tab, text="Progress")
        
        self.setup_add_tab()
        self.setup_review_tab()
        self.setup_quiz_tab()
        self.setup_progress_tab()
    
    def setup_add_tab(self):
        """Setup the content addition tab"""
        # Text area for input
        tk.Label(self.add_tab, text="Paste your notes or text:").pack(anchor='w', pady=(10,5))
        self.text_input = scrolledtext.ScrolledText(self.add_tab, height=15)
        self.text_input.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(self.add_tab)
        button_frame.pack(fill='x', pady=10)
        
        ttk.Button(button_frame, text="Generate Flashcards", 
                  command=self.generate_flashcards).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Add Manual Flashcard", 
                  command=self.add_manual_card).pack(side='left', padx=5)
        
        # Generated flashcards preview
        tk.Label(self.add_tab, text="Generated Flashcards:").pack(anchor='w', pady=(10,5))
        self.cards_preview = scrolledtext.ScrolledText(self.add_tab, height=8)
        self.cards_preview.pack(fill='both', expand=True, padx=5, pady=5)
    
    def setup_review_tab(self):
        """Setup the flashcard review tab"""
        # Current card display
        self.card_frame = ttk.LabelFrame(self.review_tab, text="Flashcard")
        self.card_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.card_label = tk.Label(self.card_frame, text="No cards to review!", 
                                  font=('Arial', 14), wraplength=600, justify='center')
        self.card_label.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Control buttons
        button_frame = ttk.Frame(self.review_tab)
        button_frame.pack(fill='x', pady=10)
        
        ttk.Button(button_frame, text="Show Answer", 
                  command=self.show_answer).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Easy", 
                  command=lambda: self.rate_card('easy')).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Hard", 
                  command=lambda: self.rate_card('hard')).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Next Card", 
                  command=self.next_card).pack(side='left', padx=5)
        
        self.current_card_index = 0
        self.showing_answer = False
    
    def setup_quiz_tab(self):
        """Setup the quiz tab"""
        # Quiz question
        self.quiz_frame = ttk.LabelFrame(self.quiz_tab, text="Quiz")
        self.quiz_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.quiz_label = tk.Label(self.quiz_frame, text="Click 'Start Quiz' to begin!", 
                                  font=('Arial', 12), wraplength=600, justify='center')
        self.quiz_label.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Answer entry
        self.answer_var = tk.StringVar()
        ttk.Entry(self.quiz_frame, textvariable=self.answer_var, 
                 font=('Arial', 12)).pack(fill='x', padx=20, pady=10)
        
        # Quiz controls
        quiz_buttons = ttk.Frame(self.quiz_frame)
        quiz_buttons.pack(fill='x', pady=10)
        
        ttk.Button(quiz_buttons, text="Start Quiz", 
                  command=self.start_quiz).pack(side='left', padx=5)
        ttk.Button(quiz_buttons, text="Submit Answer", 
                  command=self.check_answer).pack(side='left', padx=5)
        ttk.Button(quiz_buttons, text="Skip", 
                  command=self.next_quiz_question).pack(side='left', padx=5)
        
        self.quiz_cards = []
        self.current_quiz_index = 0
        self.quiz_score = 0
    
    def setup_progress_tab(self):
        """Setup progress tracking tab"""
        # Statistics
        stats_frame = ttk.LabelFrame(self.progress_tab, text="Study Statistics")
        stats_frame.pack(fill='x', padx=10, pady=10)
        
        self.stats_text = scrolledtext.ScrolledText(stats_frame, height=10)
        self.stats_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Progress buttons
        ttk.Button(self.progress_tab, text="Refresh Stats", 
                  command=self.update_stats).pack(pady=10)
    
    def extract_key_concepts(self, text):
        """Extract important concepts from text using simple NLP techniques"""
        sentences = re.split(r'[.!?]+', text)
        concepts = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 10:  # Too short
                continue
                
            # Simple question generation
            words = sentence.split()
            if len(words) > 5:  # Reasonable length for a question
                # Create flashcard pairs
                if 'is' in sentence.lower() or 'are' in sentence.lower():
                    # Definition pattern
                    question = f"What is {words[0]}?"
                    answer = sentence
                    concepts.append((question, answer))
                elif 'called' in sentence.lower():
                    # Terminology pattern
                    question = f"What is the term for: {sentence.split(' called ')[0]}?"
                    answer = sentence.split(' called ')[1]
                    concepts.append((question, answer))
                else:
                    # General Q&A
                    question = f"Explain: {sentence}"
                    answer = "Key point from the text"
                    concepts.append((question, answer))
        
        return concepts
    
    def generate_flashcards(self):
        """Generate flashcards from input text"""
        text = self.text_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Input Error", "Please enter some text first!")
            return
        
        concepts = self.extract_key_concepts(text)
        
        # Clear preview
        self.cards_preview.delete("1.0", tk.END)
        
        for i, (question, answer) in enumerate(concepts, 1):
            card = {
                'question': question,
                'answer': answer,
                'created': datetime.now().isoformat(),
                'next_review': datetime.now().isoformat(),
                'interval_index': 0,
                'ease_factor': 2.5
            }
            self.flashcards.append(card)
            
            # Add to preview
            self.cards_preview.insert(tk.END, f"Q: {question}\n")
            self.cards_preview.insert(tk.END, f"A: {answer}\n")
            self.cards_preview.insert(tk.END, "-" * 50 + "\n")
        
        self.save_data()
        messagebox.showinfo("Success", f"Generated {len(concepts)} flashcards!")
    
    def add_manual_card(self):
        """Add a manually created flashcard"""
        manual_window = tk.Toplevel(self.root)
        manual_window.title("Add Manual Flashcard")
        manual_window.geometry("500x400")
        
        tk.Label(manual_window, text="Question:").pack(anchor='w', pady=(10,5))
        question_entry = scrolledtext.ScrolledText(manual_window, height=4)
        question_entry.pack(fill='x', padx=10, pady=5)
        
        tk.Label(manual_window, text="Answer:").pack(anchor='w', pady=(10,5))
        answer_entry = scrolledtext.ScrolledText(manual_window, height=6)
        answer_entry.pack(fill='both', expand=True, padx=10, pady=5)
        
        def save_manual_card():
            question = question_entry.get("1.0", tk.END).strip()
            answer = answer_entry.get("1.0", tk.END).strip()
            
            if question and answer:
                card = {
                    'question': question,
                    'answer': answer,
                    'created': datetime.now().isoformat(),
                    'next_review': datetime.now().isoformat(),
                    'interval_index': 0,
                    'ease_factor': 2.5
                }
                self.flashcards.append(card)
                self.save_data()
                manual_window.destroy()
                messagebox.showinfo("Success", "Flashcard added!")
            else:
                messagebox.showwarning("Input Error", "Please enter both question and answer!")
        
        ttk.Button(manual_window, text="Save Flashcard", 
                  command=save_manual_card).pack(pady=10)
    
    def show_answer(self):
        """Show the answer for current flashcard"""
        if not self.flashcards:
            return
        
        card = self.flashcards[self.current_card_index]
        if self.showing_answer:
            self.card_label.config(text=card['question'])
            self.showing_answer = False
        else:
            self.card_label.config(text=f"Q: {card['question']}\n\nA: {card['answer']}")
            self.showing_answer = True
    
    def rate_card(self, rating):
        """Rate difficulty of card and schedule next review (spaced repetition)"""
        if not self.flashcards:
            return
        
        card = self.flashcards[self.current_card_index]
        
        # Simple spaced repetition algorithm
        if rating == 'easy':
            card['interval_index'] = min(card['interval_index'] + 1, len(self.intervals) - 1)
        else:  # hard
            card['interval_index'] = max(0, card['interval_index'] - 1)
        
        interval_days = self.intervals[card['interval_index']]
        card['next_review'] = (datetime.now() + timedelta(days=interval_days)).isoformat()
        
        # Log study session
        self.study_sessions.append({
            'card_id': self.current_card_index,
            'timestamp': datetime.now().isoformat(),
            'rating': rating
        })
        
        self.save_data()
        self.next_card()
    
    def next_card(self):
        """Move to next flashcard"""
        if not self.flashcards:
            return
        
        self.current_card_index = (self.current_card_index + 1) % len(self.flashcards)
        card = self.flashcards[self.current_card_index]
        self.card_label.config(text=card['question'])
        self.showing_answer = False
    
    def start_quiz(self):
        """Start a new quiz session"""
        if not self.flashcards:
            messagebox.showwarning("No Cards", "No flashcards available for quiz!")
            return
        
        self.quiz_cards = random.sample(self.flashcards, min(10, len(self.flashcards)))
        self.current_quiz_index = 0
        self.quiz_score = 0
        self.answer_var.set("")
        self.next_quiz_question()
    
    def next_quiz_question(self):
        """Move to next quiz question"""
        if self.current_quiz_index >= len(self.quiz_cards):
            self.quiz_label.config(text=f"Quiz Complete!\nScore: {self.quiz_score}/{len(self.quiz_cards)}")
            return
        
        card = self.quiz_cards[self.current_quiz_index]
        self.quiz_label.config(text=f"Question {self.current_quiz_index + 1}/{len(self.quiz_cards)}:\n\n{card['question']}")
        self.answer_var.set("")
    
    def check_answer(self):
        """Check quiz answer"""
        if self.current_quiz_index >= len(self.quiz_cards):
            return
        
        user_answer = self.answer_var.get().strip().lower()
        correct_answer = self.quiz_cards[self.current_quiz_index]['answer'].lower()
        
        # Simple answer checking
        if user_answer and any(word in correct_answer for word in user_answer.split()[:3]):
            self.quiz_score += 1
            messagebox.showinfo("Correct!", "Good job! 🎉")
        else:
            messagebox.showinfo("Incorrect", f"The answer was: {self.quiz_cards[self.current_quiz_index]['answer']}")
        
        self.current_quiz_index += 1
        self.next_quiz_question()
    
    def update_stats(self):
        """Update progress statistics"""
        self.stats_text.delete("1.0", tk.END)
        
        total_cards = len(self.flashcards)
        total_sessions = len(self.study_sessions)
        
        stats = f"""
=== STUDY STATISTICS ===

Total Flashcards: {total_cards}
Total Study Sessions: {total_sessions}

Recent Activity:
"""
        self.stats_text.insert(tk.END, stats)
        
        # Show recent sessions
        recent_sessions = self.study_sessions[-10:]  # Last 10 sessions
        for session in reversed(recent_sessions):
            card = self.flashcards[session['card_id']]
            date = datetime.fromisoformat(session['timestamp']).strftime("%Y-%m-%d %H:%M")
            self.stats_text.insert(tk.END, f"{date}: {card['question'][:50]}... ({session['rating']})\n")
    
    def save_data(self):
        """Save data to JSON file"""
        data = {
            'flashcards': self.flashcards,
            'study_sessions': self.study_sessions
        }
        try:
            with open('study_data.json', 'w') as f:
                json.dump(data, f, indent=2)
        except:
            pass  # Silently fail if can't save
    
    def load_data(self):
        """Load data from JSON file"""
        try:
            with open('study_data.json', 'r') as f:
                data = json.load(f)
                self.flashcards = data.get('flashcards', [])
                self.study_sessions = data.get('study_sessions', [])
        except:
            pass  # Silently fail if no data file

def main():
    root = tk.Tk()
    app = StudyAssistant(root)
    root.mainloop()

if __name__ == "__main__":
    main()