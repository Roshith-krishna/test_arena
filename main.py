"""
TEST ARENA - Quiz Application
Main Application File
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from database import Database

class QuizApp:
    def __init__(self):
        # Initialize database connection object at app startup
        self.db = Database()
        self.root = tk.Tk()
        self.root.title("TEST ARENA")
        self.root.geometry("1100x750")  # Slightly wider for split screen and explorer
        self.root.resizable(False, False) # Fixed size for better layout control
        
        # Modern Color Palette
        self.bg_color = "#f4f6f9"      
        self.card_color = "#ffffff"    
        self.primary_color = "#2563eb" # Royal Blue
        self.primary_dark = "#1d4ed8"  # Darker Royal Blue
        self.secondary_color = "#1e293b" # Slate 800
        self.accent_color = "#ef4444"  # Red 500
        self.text_color = "#334155"    # Slate 700
        self.text_light = "#64748b"    # Slate 500
        
        self.root.configure(bg=self.bg_color)
        
        self.user = None
        self.current_exam = None
        self.current_mode = None
        self.questions = []
        self.current_question_index = 0
        self.user_answers = {}  # index: selected_option
        self.question_states = {} # index: 'not_visited', 'visited', 'answered'
        self.score_id = None
        
        self.timer_seconds = 0
        self.timer_running = False
        self.quiz_mode = None
        self.timer_id = None
        
        # Styles
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Load Logo
        self.logo_image = None
        self.logo_small = None
        try:
            # Try to load logo (assuming it's a PNG)
            # Use a raw string for path or just filename if in same dir
            self.logo_image = tk.PhotoImage(file="logo.png")
            # Create a smaller version for the dashboard header
            # Note: subsample(x, y) reduces size by keeping every x-th pixel
            # We'll assume the logo is around 400-500px and we want it smaller
            self.logo_small = self.logo_image.subsample(8, 8)  # For header (approx 50-60px)
            self.logo_medium = self.logo_image.subsample(3, 3) # For login/signup (approx 150px)
            
            # Set Window Icon
            self.root.iconphoto(False, self.logo_image)
        except Exception:
            # Silently fail if logo not found
            self.logo_image = None
        
        # Configure Frame Styles
        self.style.configure("TFrame", background=self.bg_color)
        self.style.configure("Card.TFrame", background=self.card_color, relief="groove", borderwidth=1)
        
        # Configure Label Styles
        self.style.configure("TLabel", background=self.bg_color, foreground=self.text_color, font=('Segoe UI', 10))
        self.style.configure("Card.TLabel", background=self.card_color, foreground=self.text_color, font=('Segoe UI', 10))
        self.style.configure("Title.TLabel", background=self.bg_color, foreground=self.secondary_color, font=('Segoe UI', 28, 'bold'))
        self.style.configure("PageTitle.TLabel", background=self.bg_color, foreground=self.primary_color, font=('Segoe UI', 20, 'bold'))
        self.style.configure("Header.TLabel", background=self.card_color, foreground=self.secondary_color, font=('Segoe UI', 22, 'bold'))
        self.style.configure("SubHeader.TLabel", background=self.card_color, foreground=self.text_light, font=('Segoe UI', 10))
        self.style.configure("Error.TLabel", background=self.card_color, foreground=self.accent_color, font=('Segoe UI', 10))
        
        # Configure Button Styles
        self.style.configure("TButton", font=('Segoe UI', 10, 'bold'), borderwidth=0, padding=12)
        self.style.map("TButton",
            foreground=[('pressed', 'white'), ('active', 'white')],
            background=[('pressed', '!disabled', self.secondary_color), ('active', self.primary_color)]
        )
        self.style.configure("Primary.TButton", background=self.primary_color, foreground="white")
        self.style.map("Primary.TButton", background=[('active', self.primary_dark)])
        
        self.style.configure("Secondary.TButton", background=self.secondary_color, foreground="white")
        
        # Entry Style
        self.style.configure("TEntry", fieldbackground="white", borderwidth=0)

    def clear_window(self):
        """Clear all widgets from the window"""
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
            
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_modern_entry(self, parent, label_text, show_char=None):
        """Create a Material Design style entry (bottom border only)"""
        container = tk.Frame(parent, bg="white")
        container.pack(fill=tk.X, pady=(0, 20))
        
        # Label
        tk.Label(container, text=label_text, bg="white", fg=self.text_light, font=('Segoe UI', 9, 'bold')).pack(anchor="w", pady=(0, 2))
        
        # Entry Frame (for border)
        border_frame = tk.Frame(container, bg="#e2e8f0", height=2) # Default border color
        border_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Entry Widget
        entry = tk.Entry(container, font=('Segoe UI', 11), bd=0, bg="white", highlightthickness=0)
        entry.pack(fill=tk.X, pady=(0, 2)) # Spacing above line
        
        if show_char:
            entry.configure(show=show_char)
            
        def on_focus(e):
            border_frame.configure(bg=self.primary_color, height=2)
            
        def on_leave(e):
            border_frame.configure(bg="#e2e8f0", height=2)
            
        entry.bind("<FocusIn>", on_focus, add='+')
        entry.bind("<FocusOut>", on_leave, add='+')
        
        return entry

    def create_gradient_sidebar(self, parent):
        """Create a stylish sidebar with a gradient feel using canvas"""
        sidebar = tk.Canvas(parent, bg=self.primary_color, highlightthickness=0)
        sidebar.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Draw some modern shapes for background interest
        sidebar.create_oval(-50, -50, 300, 300, fill="#3b82f6", outline="") # Lighter blue circle
        sidebar.create_oval(200, 400, 600, 800, fill="#1d4ed8", outline="") # Darker blue circle
        
        # App Branding
        sidebar.create_text(200, 250, text="TEST ARENA", font=('Segoe UI', 32, 'bold'), fill="white")
        sidebar.create_text(200, 300, text="Master Your Competitive Exams", font=('Segoe UI', 12), fill="#bfdbfe")
        
        # Feature List
        features = ["✓ Real Exam Simulation", "✓ Performance Analytics", "✓ Detailed Solutions"]
        y_pos = 400
        for feature in features:
            sidebar.create_text(200, y_pos, text=feature, font=('Segoe UI', 11), fill="white")
            y_pos += 40
            
        return sidebar

    def create_header(self, title):
        """Create a standard header"""
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill=tk.X, pady=20)
        
        lbl_title = ttk.Label(header_frame, text=title, style="PageTitle.TLabel")
        lbl_title.pack()
        
        ttk.Separator(self.root, orient='horizontal').pack(fill=tk.X, padx=50, pady=10)

    def start(self):
        """Start the application"""
        # Attempt to establish database connection when app starts
        if not self.db.connect():
            messagebox.showerror("Database Error", "Failed to connect to database.\nPlease check your configuration.")
            return
        
        self.show_login_menu()
        self.root.mainloop()
        # Close database connection when app is closed
        self.db.disconnect()

    def show_login_menu(self):
        self.clear_window()
        
        # Main Container (Centered)
        container = ttk.Frame(self.root)
        container.place(relx=0.5, rely=0.5, anchor="center")
        
        # App Title
        ttk.Label(container, text="TEST ARENA", style="Title.TLabel").pack(pady=(0, 5))
        ttk.Label(container, text="Master Your Competitive Exams", font=('Segoe UI', 12), foreground="#7f8c8d").pack(pady=(0, 30))
        
        # Login Card
        card = ttk.Frame(container, style="Card.TFrame", padding=40)
        card.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(card, text="Welcome Back", style="Header.TLabel").pack(pady=(0, 5))
        ttk.Label(card, text="Please login to access your quizzes", style="SubHeader.TLabel").pack(pady=(0, 20))
        
        # Buttons
        ttk.Button(card, text="Login", style="Primary.TButton", command=self.show_login, width=30).pack(pady=10)
        ttk.Button(card, text="Create Account", style="Secondary.TButton", command=self.show_signup, width=30).pack(pady=10)
        
        ttk.Separator(card, orient='horizontal').pack(fill=tk.X, pady=20)
        
        ttk.Button(card, text="Exit Application", command=self.root.quit, width=30).pack(pady=(0, 0))

    def show_login(self):
        self.clear_window()
        
        # Split Layout Container
        main_container = tk.Frame(self.root, bg="white")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Left Sidebar (40%)
        left_frame = tk.Frame(main_container, width=400, bg=self.primary_color)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        left_frame.pack_propagate(False) # Force width
        
        self.create_gradient_sidebar(left_frame)
        
        # Right Content (60%)
        right_frame = tk.Frame(main_container, bg="white")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Login Form Centered in Right Frame
        form_wrapper = tk.Frame(right_frame, bg="white", padx=60)
        form_wrapper.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.8)
        
        # Logo (if available)
        if self.logo_image:
            logo_lbl = tk.Label(form_wrapper, image=self.logo_medium, bg="white")
            logo_lbl.pack(pady=(0, 20))
        
        # Header
        tk.Label(form_wrapper, text="Welcome Back", font=('Segoe UI', 24, 'bold'), bg="white", fg=self.secondary_color).pack(anchor="w", pady=(0, 5))
        tk.Label(form_wrapper, text="Please enter your details to sign in.", font=('Segoe UI', 10), bg="white", fg=self.text_light).pack(anchor="w", pady=(0, 30))
        
        # Inputs
        self.entry_user_login = self.create_modern_entry(form_wrapper, "USERNAME")
        self.entry_pass_login = self.create_modern_entry(form_wrapper, "PASSWORD", show_char="*")
        
        # Forgot Password Link (Visual Only)
        tk.Label(form_wrapper, text="Forgot Password?", font=('Segoe UI', 9), bg="white", fg=self.primary_color, cursor="hand2").pack(anchor="e", pady=(0, 20))

        def attempt_login():
            username = self.entry_user_login.get().strip()
            password = self.entry_pass_login.get().strip()
            
            if not username or not password:
                messagebox.showerror("Error", "Please enter both username and password.")
                return
            
            # Query database to verify user credentials (authenticate user)
            user = self.db.verify_user(username, password)
            if user:
                self.user = user
                # messagebox.showinfo("Success", f"Welcome back, {user['name']}!") # Removed popup for smoother UX
                self.show_main_menu()
            else:
                messagebox.showerror("Error", "Invalid username or password!")

        # Login Button
        login_btn = tk.Button(form_wrapper, text="Sign In", 
                             font=('Segoe UI', 11, 'bold'), 
                             bg=self.primary_color, fg="white", 
                             activebackground=self.primary_dark, activeforeground="white",
                             bd=0, pady=12, cursor="hand2",
                             command=attempt_login)
        login_btn.pack(fill=tk.X, pady=(10, 20))
        
        # Footer
        footer_frame = tk.Frame(form_wrapper, bg="white")
        footer_frame.pack()
        tk.Label(footer_frame, text="Don't have an account?", font=('Segoe UI', 10), bg="white", fg=self.text_light).pack(side=tk.LEFT)
        
        signup_link = tk.Label(footer_frame, text="Sign up for free", font=('Segoe UI', 10, 'bold'), bg="white", fg=self.primary_color, cursor="hand2")
        signup_link.pack(side=tk.LEFT, padx=5)
        signup_link.bind("<Button-1>", lambda e: self.show_signup())
        
        # Back to Home
        back_link = tk.Label(form_wrapper, text="← Back to Home", font=('Segoe UI', 9), bg="white", fg=self.text_light, cursor="hand2")
        back_link.pack(pady=30)
        back_link.bind("<Button-1>", lambda e: self.show_login_menu())


    def create_form_row(self, parent):
        """Create a row container for 2-column form layout"""
        row = tk.Frame(parent, bg="white")
        row.pack(fill=tk.X, pady=(0, 10))
        return row

    def create_form_col(self, parent):
        """Create a column container for form inputs"""
        col = tk.Frame(parent, bg="white")
        col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        return col

    def show_signup(self):
        self.clear_window()
        
        # Split Layout Container
        main_container = tk.Frame(self.root, bg="white")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Left Sidebar (40%)
        left_frame = tk.Frame(main_container, width=400, bg=self.primary_color)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        left_frame.pack_propagate(False) # Force width
        
        self.create_gradient_sidebar(left_frame)
        
        # Right Content (60%)
        right_frame = tk.Frame(main_container, bg="white")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Signup Form Centered
        form_wrapper = tk.Frame(right_frame, bg="white", padx=50)
        form_wrapper.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9)
        
        # Logo (if available)
        if self.logo_image:
            logo_lbl = tk.Label(form_wrapper, image=self.logo_medium, bg="white")
            logo_lbl.pack(pady=(0, 20))
        
        # Header
        tk.Label(form_wrapper, text="Create Account", font=('Segoe UI', 22, 'bold'), bg="white", fg=self.secondary_color).pack(anchor="w", pady=(0, 5))
        tk.Label(form_wrapper, text="Join us to start your preparation journey.", font=('Segoe UI', 10), bg="white", fg=self.text_light).pack(anchor="w", pady=(0, 25))
        
        self.entries = {}
        
        # Row 1: Name & Username
        row1 = self.create_form_row(form_wrapper)
        col1 = self.create_form_col(row1)
        col2 = self.create_form_col(row1)
        self.entries["Full Name"] = self.create_modern_entry(col1, "FULL NAME")
        self.entries["Username"] = self.create_modern_entry(col2, "USERNAME")
        
        # Row 2: Email & Phone
        row2 = self.create_form_row(form_wrapper)
        col3 = self.create_form_col(row2)
        col4 = self.create_form_col(row2)
        self.entries["Email"] = self.create_modern_entry(col3, "EMAIL")
        self.entries["Phone"] = self.create_modern_entry(col4, "PHONE")
        
        # Row 3: Password & Confirm
        row3 = self.create_form_row(form_wrapper)
        col5 = self.create_form_col(row3)
        col6 = self.create_form_col(row3)
        self.entries["Password"] = self.create_modern_entry(col5, "PASSWORD", show_char="*")
        self.entries["Confirm Password"] = self.create_modern_entry(col6, "CONFIRM PASSWORD", show_char="*")
            
        def attempt_signup():
            name = self.entries["Full Name"].get().strip()
            username = self.entries["Username"].get().strip()
            password = self.entries["Password"].get().strip()
            confirm = self.entries["Confirm Password"].get().strip()
            email = self.entries["Email"].get().strip()
            phone = self.entries["Phone"].get().strip()
            
            if not name or not username or not password:
                messagebox.showerror("Error", "Please fill in required fields.")
                return
            
            # Check if username already exists in database
            if self.db.check_username_exists(username):
                messagebox.showerror("Error", "Username already exists!")
                return
                
            if password != confirm:
                messagebox.showerror("Error", "Passwords do not match!")
                return
            
            # INSERT new user record into database with encrypted password
            if self.db.create_user(name, username, password, email, phone):
                messagebox.showinfo("Success", "Account created! Please login.")
                self.show_login()
            else:
                messagebox.showerror("Error", "Failed to create account.")

        # Create Account Button
        signup_btn = tk.Button(form_wrapper, text="Create Account", 
                             font=('Segoe UI', 11, 'bold'), 
                             bg=self.primary_color, fg="white", 
                             activebackground=self.primary_dark, activeforeground="white",
                             bd=0, pady=12, cursor="hand2",
                             command=attempt_signup)
        signup_btn.pack(fill=tk.X, pady=(20, 20))
        
        # Footer
        footer_frame = tk.Frame(form_wrapper, bg="white")
        footer_frame.pack()
        tk.Label(footer_frame, text="Already have an account?", font=('Segoe UI', 10), bg="white", fg=self.text_light).pack(side=tk.LEFT)
        
        login_link = tk.Label(footer_frame, text="Sign In", font=('Segoe UI', 10, 'bold'), bg="white", fg=self.primary_color, cursor="hand2")
        login_link.pack(side=tk.LEFT, padx=5)
        login_link.bind("<Button-1>", lambda e: self.show_login())


    def create_dashboard_card(self, parent, title, subtitle, command, color, icon_text):
        """Create a clickable card for the dashboard"""
        card = tk.Frame(parent, bg="white", cursor="hand2")
        # card.pack_propagate(False) # Let it expand naturally
        
        # Inner padding frame
        inner = tk.Frame(card, bg="white", padx=20, pady=20)
        inner.pack(fill=tk.BOTH, expand=True)

        # Icon/Color Strip (Top Border)
        strip = tk.Frame(card, bg=color, height=4)
        strip.pack(side=tk.TOP, fill=tk.X)
        
        # Content
        # Icon
        icon_lbl = tk.Label(inner, text=icon_text, font=('Segoe UI Symbol', 28), bg="white", fg=color)
        icon_lbl.pack(anchor="w", pady=(0, 10))
        
        # Title
        title_lbl = tk.Label(inner, text=title, font=('Segoe UI', 14, 'bold'), bg="white", fg=self.text_color)
        title_lbl.pack(anchor="w", pady=(0, 5))
        
        # Subtitle
        sub_lbl = tk.Label(inner, text=subtitle, font=('Segoe UI', 10), bg="white", fg=self.text_light, wraplength=200, justify="left")
        sub_lbl.pack(anchor="w")
        
        # Hover Effect
        def on_enter(e):
            card.configure(bg="#f1f5f9") # Light slate background
            inner.configure(bg="#f1f5f9")
            icon_lbl.configure(bg="#f1f5f9")
            title_lbl.configure(bg="#f1f5f9")
            sub_lbl.configure(bg="#f1f5f9")
            
        def on_leave(e):
            card.configure(bg="white")
            inner.configure(bg="white")
            icon_lbl.configure(bg="white")
            title_lbl.configure(bg="white")
            sub_lbl.configure(bg="white")
            
        def on_click(e):
            command()
            
        # Bind events to all widgets in the card
        for widget in [card, inner, icon_lbl, title_lbl, sub_lbl]:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", on_click)
            
        return card

    def show_main_menu(self):
        self.clear_window()
        
        # Top Navigation Bar
        nav_bar = tk.Frame(self.root, bg="white", height=70) # Increased height
        nav_bar.pack(fill=tk.X, side=tk.TOP)
        nav_bar.pack_propagate(False)
        
        # Shadow Line
        tk.Frame(self.root, bg="#e2e8f0", height=1).pack(fill=tk.X, side=tk.TOP)
        
        # Logo Area (Left)
        logo_frame = tk.Frame(nav_bar, bg="white")
        logo_frame.pack(side=tk.LEFT, padx=30, pady=15)
        
        if self.logo_small:
            tk.Label(logo_frame, image=self.logo_small, bg="white").pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Label(logo_frame, text="TEST", font=('Segoe UI', 16, 'bold'), bg="white", fg=self.secondary_color).pack(side=tk.LEFT)
        tk.Label(logo_frame, text="ARENA", font=('Segoe UI', 16, 'bold'), bg="white", fg=self.primary_color).pack(side=tk.LEFT, padx=(2, 0))
        
        # User Profile Area (Right)
        if self.user: # Safety check
            user_frame = tk.Frame(nav_bar, bg="white")
            user_frame.pack(side=tk.RIGHT, padx=30)
            
            # Avatar Circle (Simulated)
            avatar = tk.Label(user_frame, text=self.user['name'][0].upper(), 
                            font=('Segoe UI', 12, 'bold'), bg=self.primary_color, fg="white", 
                            width=3, pady=5)
            # avatar.pack(side=tk.LEFT, padx=(0, 10)) # Simple circle simulation
            
            tk.Label(user_frame, text=f"Hello, {self.user['name'].split()[0]}", font=('Segoe UI', 11, 'bold'), bg="white", fg=self.text_color).pack(side=tk.LEFT, padx=15)
            
            # Modern Logout Button
            logout_btn = tk.Button(user_frame, text="Logout", font=('Segoe UI', 9, 'bold'), 
                                 bg="white", fg=self.accent_color, bd=1, relief="solid", 
                                 padx=15, pady=5, cursor="hand2",
                                 command=self.logout)
            logout_btn.configure(activebackground="#fee2e2", activeforeground=self.accent_color)
            logout_btn.pack(side=tk.LEFT)
        
        # Main Dashboard Content
        content = tk.Frame(self.root, bg=self.bg_color)
        content.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        # Welcome Section
        tk.Label(content, text="Dashboard", font=('Segoe UI', 26, 'bold'), bg=self.bg_color, fg=self.secondary_color).pack(anchor="w", pady=(0, 5))
        tk.Label(content, text="Select an option below to get started.", font=('Segoe UI', 11), bg=self.bg_color, fg=self.text_light).pack(anchor="w", pady=(0, 30))
        
        # Cards Grid
        cards_frame = tk.Frame(content, bg=self.bg_color)
        cards_frame.pack(fill=tk.X)
        
        # Define Cards
        # Card 1: Start Quiz (Blue)
        self.create_dashboard_card(cards_frame, 
                                      "Start New Quiz", 
                                      "Choose a subject and challenge yourself with timed exams.", 
                                      self.show_exam_selection,
                                      self.primary_color, "📝").grid(row=0, column=0, padx=(0, 20), sticky="nsew")
        
        # Stats Card
        self.create_dashboard_card(cards_frame, "Performance Stats", "View your strong & weak areas", 
                                 self.show_analytics, "#9C27B0", "📊").grid(row=0, column=1, padx=(0, 20), sticky="nsew")
        
        # DBMS Explorer Card
        self.create_dashboard_card(cards_frame, "Database Explorer", "Inspect system tables & data", 
                                 self.show_db_explorer, "#FF9800", "🗄️").grid(row=0, column=2, padx=(0, 20), sticky="nsew")
        
        # History Card
        self.create_dashboard_card(cards_frame, "Attempt History", "Review your past performance", 
                                 self.show_history, "#2196F3", "🕰️").grid(row=1, column=0, padx=(0, 20), pady=(20,0), sticky="nsew")
        
        # Card 3: About (Purple)
        self.create_dashboard_card(cards_frame, 
                                      "About Platform", 
                                      "Learn more about Test Arena features and updates.", 
                                      self.show_about,
                                      "#8b5cf6", "ℹ️").grid(row=1, column=1, padx=(0, 20), pady=(20,0), sticky="nsew")
        
        # Configure Grid Weights so cards expand equally
        for i in range(3):
            cards_frame.grid_columnconfigure(i, weight=1)

    def logout(self):
        self.user = None
        self.show_login_menu()

    def create_exam_card(self, parent, exam, command):
        """Create a stylized card for an exam"""
        colors = ["#3b82f6", "#10b981", "#8b5cf6", "#f59e0b", "#ef4444", "#ec4899"]
        # Use exam name hash to pick a consistent color
        color = colors[hash(exam['exam_name']) % len(colors)]
        
        card = tk.Frame(parent, bg="white", cursor="hand2", highlightbackground="#e2e8f0", highlightthickness=1)
        
        # Color Strip
        tk.Frame(card, bg=color, height=6).pack(fill=tk.X)
        
        content = tk.Frame(card, bg="white", padx=20, pady=20)
        content.pack(fill=tk.BOTH, expand=True)
        
        # Exam Name (Large)
        tk.Label(content, text=exam['exam_name'], font=('Segoe UI', 18, 'bold'), bg="white", fg=self.secondary_color).pack(anchor="w", pady=(0, 5))
        
        # Description (truncated if needed)
        desc = exam.get('description', 'No description available')
        tk.Label(content, text=desc, font=('Segoe UI', 10), bg="white", fg=self.text_light, wraplength=220, justify="left").pack(anchor="w", pady=(0, 15))
        
        # Stats Row
        stats = tk.Frame(content, bg="white")
        stats.pack(fill=tk.X, pady=(0, 15))
        
        # Duration
        tk.Label(stats, text="⏱️", font=('Segoe UI', 10), bg="white").pack(side=tk.LEFT)
        tk.Label(stats, text=f"{exam['duration_minutes']} min", font=('Segoe UI', 10, 'bold'), bg="white", fg=self.text_color).pack(side=tk.LEFT, padx=(5, 15))
        
        # Questions
        tk.Label(stats, text="❓", font=('Segoe UI', 10), bg="white").pack(side=tk.LEFT)
        tk.Label(stats, text=f"{exam['total_questions']} Qs", font=('Segoe UI', 10, 'bold'), bg="white", fg=self.text_color).pack(side=tk.LEFT, padx=(5, 0))
        
        # Action Button (Fake, for visual)
        btn = tk.Label(content, text="Start Exam →", font=('Segoe UI', 10, 'bold'), bg="#f1f5f9", fg=self.primary_color, padx=15, pady=8)
        btn.pack(fill=tk.X)
        
        # Hover & Click Logic
        def on_enter(e):
            card.configure(highlightbackground=color, highlightthickness=2)
            btn.configure(bg=color, fg="white")
            
        def on_leave(e):
            card.configure(highlightbackground="#e2e8f0", highlightthickness=1)
            btn.configure(bg="#f1f5f9", fg=self.primary_color)
            
        def on_click(e):
            command(exam)
            
        for widget in [card, content, btn] + list(content.winfo_children()) + list(stats.winfo_children()):
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", on_click)
            
        return card

    def show_exam_selection(self):
        self.clear_window()
        
        # Simple Top Bar
        top_bar = tk.Frame(self.root, bg="white", height=60, pady=10, padx=30)
        top_bar.pack(fill=tk.X)
        
        tk.Button(top_bar, text="← Back", font=('Segoe UI', 10), bg="white", fg=self.text_light, bd=0, cursor="hand2", 
                 command=self.show_main_menu).pack(side=tk.LEFT)
        
        tk.Label(top_bar, text="Select Exam", font=('Segoe UI', 16, 'bold'), bg="white", fg=self.secondary_color).pack(side=tk.LEFT, padx=20)
        
        # Main Content Area
        container = tk.Frame(self.root, bg=self.bg_color)
        container.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)
        
        # Scrollable Area
        canvas = tk.Canvas(container, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.bg_color)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Fetch all available exams from database to display as options
        exams = self.db.get_all_exams()
        
        if not exams:
            tk.Label(scrollable_frame, text="No exams found.", font=('Segoe UI', 14), bg=self.bg_color, fg=self.text_light).pack(pady=50)
            return

        # Grid Layout Logic
        columns = 3
        for i, exam in enumerate(exams):
            row = i // columns
            col = i % columns
            
            card = self.create_exam_card(scrollable_frame, exam, self.show_mode_selection)
            card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
        # Configure columns to expand
        for i in range(columns):
            scrollable_frame.grid_columnconfigure(i, weight=1)

    def create_mode_card(self, parent, title, subtitle, icon, color, command):
        """Create a large clickable card for mode selection"""
        card = tk.Frame(parent, bg="white", cursor="hand2", highlightbackground="#e2e8f0", highlightthickness=1)
        
        # Icon Area (Left)
        left = tk.Frame(card, bg=color, width=100)
        left.pack(side=tk.LEFT, fill=tk.Y)
        left.pack_propagate(False)
        
        tk.Label(left, text=icon, font=('Segoe UI Symbol', 32), bg=color, fg="white").place(relx=0.5, rely=0.5, anchor="center")
        
        # Content Area (Right)
        right = tk.Frame(card, bg="white", padx=30, pady=30)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        tk.Label(right, text=title, font=('Segoe UI', 18, 'bold'), bg="white", fg=self.text_color).pack(anchor="w", pady=(0, 5))
        tk.Label(right, text=subtitle, font=('Segoe UI', 11), bg="white", fg=self.text_light, justify="left", wraplength=400).pack(anchor="w", pady=(0, 20))
        
        # Button/Indicator
        btn = tk.Label(right, text="Select Mode →", font=('Segoe UI', 11, 'bold'), bg="#f1f5f9", fg=color, padx=20, pady=10)
        btn.pack(anchor="w")
        
        # Interactions
        def on_enter(e):
            card.configure(highlightbackground=color, highlightthickness=2)
            btn.configure(bg=color, fg="white")
            
        def on_leave(e):
            card.configure(highlightbackground="#e2e8f0", highlightthickness=1)
            btn.configure(bg="#f1f5f9", fg=color)
            
        def on_click(e):
            command()
            
        # Recursive bind
        def bind_all(widget):
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", on_click)
            for child in widget.winfo_children():
                bind_all(child)
        
        bind_all(card)
        return card

    def show_mode_selection(self, exam):
        self.current_exam = exam
        self.clear_window()
        
        # Header
        header = tk.Frame(self.root, bg="white", height=80, padx=40)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # Back Button
        tk.Button(header, text="← Back", font=('Segoe UI', 11), bg="white", fg=self.text_light, bd=0, cursor="hand2", 
                 command=self.show_exam_selection).pack(side=tk.LEFT)
        
        # Title
        tk.Label(header, text=f"{exam['exam_name']} - Select Mode", font=('Segoe UI', 20, 'bold'), bg="white", fg=self.secondary_color).pack(side=tk.LEFT, padx=30)

        # Content Container
        content = tk.Frame(self.root, bg=self.bg_color)
        content.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        # Mode Cards
        # Exam Mode
        card1 = self.create_mode_card(content, 
            "Exam Mode", 
            "Simulate real exam conditions. Strict time limits, no feedback until submission, and detailed scorecard at the end.",
            "⏱️", 
            self.accent_color,
            lambda: self.start_quiz("Exam")
        )
        card1.pack(fill=tk.X, pady=(0, 20))
        
        # Free Trial Mode
        card2 = self.create_mode_card(content, 
            "Practice Mode", 
            "Learn at your own pace. Get immediate feedback on every question, view solutions, and no time pressure.",
            "🎓", 
            "#10b981", # Green
            lambda: self.start_quiz("Free Trial")
        )
        card2.pack(fill=tk.X)

    def start_quiz(self, mode):
        self.quiz_mode = mode
        # Fetch all questions for selected exam from database, shuffled via ORDER BY RANDOM()
        self.questions = self.db.get_questions_by_exam(self.current_exam['exam_id'])
        
        if not self.questions:
            messagebox.showwarning("Warning", "No questions available for this exam.")
            return
            
        # Shuffle handled by DB SQL RANDOM()
        self.questions = self.questions[:self.current_exam['total_questions']]
        self.user_answers = {}
        self.question_states = {i: 'unopened' for i in range(len(self.questions))}
        self.current_question_index = 0
        self.start_time = datetime.now()
        
        self.show_question()

    def jump_to_question(self, index):
        """Navigate to a specific question index"""
        # Save current answer if any
        if hasattr(self, 'var_answer'):
            self.user_answers[self.current_question_index] = self.var_answer.get()
            if self.user_answers[self.current_question_index] != "N":
                self.question_states[self.current_question_index] = 'answered'
            elif self.question_states[self.current_question_index] != 'answered':
                 self.question_states[self.current_question_index] = 'unanswered'

        self.current_question_index = index
        self.show_question()

    def create_option_card(self, parent, text, value):
        """Create a clickable option card that mimics a radio button behavior"""
        
        card = tk.Frame(parent, bg="white", cursor="hand2", highlightbackground="#e2e8f0", highlightthickness=1)
        card.pack(fill=tk.X, pady=6)
        
        # Layout: [Radio Circle] [Text]
        inner = tk.Frame(card, bg="white", padx=15, pady=12)
        inner.pack(fill=tk.BOTH, expand=True)
        
        # Fake Radio Circle
        circle = tk.Canvas(inner, width=20, height=20, bg="white", highlightthickness=0)
        circle.pack(side=tk.LEFT)
        circle_id = circle.create_oval(2, 2, 18, 18, outline="#cbd5e1", width=2)
        fill_id = circle.create_oval(5, 5, 15, 15, fill="white", outline="") # Initially hidden/white
        
        # Option Label
        lbl = tk.Label(inner, text=text, font=('Segoe UI', 11), bg="white", fg=self.text_color, justify="left", wraplength=600)
        lbl.pack(side=tk.LEFT, padx=15)
        
        # Check State
        def update_state(*args):
            current = self.var_answer.get()
            if current == value:
                card.configure(highlightbackground=self.primary_color, highlightthickness=2, bg="#eff6ff")
                inner.configure(bg="#eff6ff")
                circle.configure(bg="#eff6ff")
                lbl.configure(bg="#eff6ff", fg=self.primary_color, font=('Segoe UI', 11, 'bold'))
                circle.itemconfig(circle_id, outline=self.primary_color)
                circle.itemconfig(fill_id, fill=self.primary_color)
            else:
                card.configure(highlightbackground="#e2e8f0", highlightthickness=1, bg="white")
                inner.configure(bg="white")
                circle.configure(bg="white")
                lbl.configure(bg="white", fg=self.text_color, font=('Segoe UI', 11))
                circle.itemconfig(circle_id, outline="#cbd5e1")
                circle.itemconfig(fill_id, fill="white") # Or transparent effect
        
        # Initial check
        update_state()
        
        # Listen for changes
        self.var_answer.trace_add("write", update_state)
        
        # Click Handler
        def on_click(e):
            self.var_answer.set(value)
            
        for w in [card, inner, circle, lbl]:
            w.bind("<Button-1>", on_click)
            
        return card

    def show_question(self):
        self.clear_window()
        
        if self.current_question_index >= len(self.questions):
            self.finish_quiz()
            return
            
        question = self.questions[self.current_question_index]
        
        # Mark current question as 'visited' (unanswered until an option is picked)
        if self.question_states[self.current_question_index] == 'unopened':
            self.question_states[self.current_question_index] = 'unanswered'
            
        # --- Main Layout: [Nav Grid (Left)] [Question (Center)] ---
        main_layout = tk.Frame(self.root, bg=self.bg_color)
        main_layout.pack(fill=tk.BOTH, expand=True)
        
        # 1. Left Navigation Sidebar (Grid of Questions)
        nav_sidebar = tk.Frame(main_layout, bg="white", width=250, highlightbackground="#e2e8f0", highlightthickness=1)
        nav_sidebar.pack(side=tk.LEFT, fill=tk.Y)
        nav_sidebar.pack_propagate(False)
        
        tk.Label(nav_sidebar, text="Question Navigation", font=('Segoe UI', 12, 'bold'), bg="white", fg=self.secondary_color, pady=20).pack()
        
        # Scrollable Grid for many questions
        nav_canvas = tk.Canvas(nav_sidebar, bg="white", highlightthickness=0)
        nav_scroll = ttk.Scrollbar(nav_sidebar, orient="vertical", command=nav_canvas.yview)
        grid_container = tk.Frame(nav_canvas, bg="white")
        
        grid_container.bind("<Configure>", lambda e: nav_canvas.configure(scrollregion=nav_canvas.bbox("all")))
        nav_canvas.create_window((0, 0), window=grid_container, anchor="nw", width=230)
        nav_canvas.configure(yscrollcommand=nav_scroll.set)
        
        nav_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        nav_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate Grid
        cols = 4
        for i in range(len(self.questions)):
            r, c = divmod(i, cols)
            state = self.question_states[i]
            
            # Color logic
            btn_bg = "#f1f5f9" # Unopened/Default
            btn_fg = self.text_color
            if i == self.current_question_index:
                btn_bg = self.primary_color
                btn_fg = "white"
            elif state == 'answered':
                btn_bg = "#10b981" # Green
                btn_fg = "white"
            elif state == 'unanswered':
                btn_bg = "#ef4444" # Red
                btn_fg = "white"
                
            btn = tk.Button(grid_container, text=str(i+1), font=('Segoe UI', 9, 'bold'), 
                           bg=btn_bg, fg=btn_fg, width=4, bd=0, pady=8, cursor="hand2",
                           command=lambda idx=i: self.jump_to_question(idx))
            btn.grid(row=r, column=c, padx=4, pady=4)

        # Legend Area at bottom of sidebar
        legend = tk.Frame(nav_sidebar, bg="white", pady=15, padx=10)
        legend.pack(side=tk.BOTTOM, fill=tk.X)
        for color, label in [("#10b981", "Answered"), ("#ef4444", "Unanswered"), ("#f1f5f9", "Not Viewed")]:
            row = tk.Frame(legend, bg="white")
            row.pack(anchor="w", pady=2)
            tk.Frame(row, bg=color, width=12, height=12).pack(side=tk.LEFT, padx=(0, 10))
            tk.Label(row, text=label, font=('Segoe UI', 8), bg="white", fg=self.text_light).pack(side=tk.LEFT)

        # 2. Right Side: Question Area
        q_area = tk.Frame(main_layout, bg=self.bg_color)
        q_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Header (Within Question Area)
        header = tk.Frame(q_area, bg="white", height=60, padx=30)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text=f"{self.current_exam['exam_name']} - {self.quiz_mode} Mode", font=('Segoe UI', 12, 'bold'), bg="white", fg=self.secondary_color).pack(side=tk.LEFT)
        
        # Timer / Practice Info
        self.lbl_timer = tk.Label(header, text="", font=('Segoe UI', 12, 'bold'), bg="white", fg=self.accent_color)
        self.lbl_timer.pack(side=tk.RIGHT)
        if self.quiz_mode == "Exam":
            self.update_timer()
        else:
            self.lbl_timer.config(text="Practice Mode", fg="#10b981")

        # Scrollable Question Content (for long questions)
        q_canvas = tk.Canvas(q_area, bg=self.bg_color, highlightthickness=0)
        q_scroll = ttk.Scrollbar(q_area, orient="vertical", command=q_canvas.yview)
        q_container = tk.Frame(q_canvas, bg=self.bg_color, padx=40, pady=30)
        
        q_container.bind("<Configure>", lambda e: q_canvas.configure(scrollregion=q_canvas.bbox("all")))
        q_canvas.create_window((0, 0), window=q_container, anchor="nw", width=800) # Adjust width
        q_canvas.configure(yscrollcommand=q_scroll.set)
        
        q_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        q_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Question Metadata (Subject & PYQ Year/Source)
        meta_frame = tk.Frame(q_container, bg=self.bg_color)
        meta_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(meta_frame, text=question['subject_name'], font=('Segoe UI', 9, 'bold'), 
                bg="#e0f2fe", fg="#0369a1", padx=10, pady=3).pack(side=tk.LEFT)
        
        if question.get('pyq_year'):
            tk.Label(meta_frame, text=f"{question['pyq_source']} ({question['pyq_year']})", 
                    font=('Segoe UI', 9, 'italic'), bg=self.bg_color, fg=self.text_light).pack(side=tk.LEFT, padx=15)

        # Question Text
        tk.Label(q_container, text=question['question_text'], font=('Segoe UI', 16), bg=self.bg_color, 
                fg=self.secondary_color, wraplength=700, justify="left").pack(anchor="w", pady=(0, 30))
        
        # Options
        self.var_answer = tk.StringVar(value=self.user_answers.get(self.current_question_index, "N"))
        
        for opt, text in [('A', question['option_a']), ('B', question['option_b']), 
                          ('C', question['option_c']), ('D', question['option_d'])]:
            self.create_option_card(q_container, text, opt)
            
        # Solution Area
        self.solution_frame = tk.Frame(q_container, bg=self.bg_color, pady=20)
        self.solution_frame.pack(fill=tk.X)

        # 3. Bottom Navigation Bar
        nav_footer = tk.Frame(self.root, bg="white", height=70, padx=30, highlightbackground="#e2e8f0", highlightthickness=1)
        nav_footer.pack(fill=tk.X, side=tk.BOTTOM)
        nav_footer.pack_propagate(False)
        
        # Previous Button
        prev_btn = tk.Button(nav_footer, text="← Previous", font=('Segoe UI', 10), 
                           bg="white", fg=self.text_color, bd=1, relief="solid", padx=15, pady=8,
                           state=tk.NORMAL if self.current_question_index > 0 else tk.DISABLED,
                           command=lambda: self.jump_to_question(self.current_question_index - 1))
        prev_btn.pack(side=tk.LEFT)
        
        # Submit/Finish (Right)
        submit_btn = tk.Button(nav_footer, text="Submit Quiz", font=('Segoe UI', 10, 'bold'), 
                            bg=self.accent_color, fg="white", bd=0, padx=20, pady=10,
                            command=self.finish_quiz)
        submit_btn.pack(side=tk.RIGHT)
        
        # Next Button
        next_btn = tk.Button(nav_footer, text="Next Question", font=('Segoe UI', 10, 'bold'), 
                           bg=self.primary_color, fg="white", bd=0, padx=20, pady=10,
                           command=lambda: self.jump_to_question(self.current_question_index + 1))
        if self.current_question_index < len(self.questions) - 1:
            next_btn.pack(side=tk.RIGHT, padx=10)
        
        # Check Answer (Only for Practice Mode)
        if self.quiz_mode == "Free Trial":
            self.check_btn = tk.Button(nav_footer, text="Check Answer", font=('Segoe UI', 10, 'bold'), 
                                     bg="#10b981", fg="white", bd=0, padx=20, pady=10, 
                                     command=self.check_answer_trial)
            self.check_btn.pack(side=tk.RIGHT, padx=10)

    def update_timer(self):
        if self.quiz_mode != "Exam":
            return
            
        duration = self.current_exam['duration_minutes']
        end_time = self.start_time + timedelta(minutes=duration)
        remaining = end_time - datetime.now()
        
        if remaining.total_seconds() <= 0:
            self.finish_quiz()
            return
            
        minutes = int(remaining.total_seconds() // 60)
        seconds = int(remaining.total_seconds() % 60)
        self.lbl_timer.config(text=f"Time Left: {minutes:02d}:{seconds:02d}")
        
        self.timer_id = self.root.after(1000, self.update_timer)

    def check_answer_trial(self):
        selected = self.var_answer.get()
        question = self.questions[self.current_question_index]
        
        # Clear previous feedback if any
        for widget in self.solution_frame.winfo_children():
            widget.destroy()
            
        if selected == "N":
            messagebox.showinfo("Skipped", "Please select an answer first.")
            return

        is_correct = (selected == question['correct_option'])
        
        # Determine styles
        bg_color = "#dcfce7" if is_correct else "#fee2e2" # Green-100 vs Red-100
        border_color = "#10b981" if is_correct else "#ef4444" 
        text_color = "#14532d" if is_correct else "#7f1d1d"
        title = "Correct Answer!" if is_correct else "Incorrect Answer"
        icon = "✅" if is_correct else "❌"
        
        # Create Feedback Card
        card = tk.Frame(self.solution_frame, bg=bg_color, highlightbackground=border_color, highlightthickness=1, padx=20, pady=20)
        card.pack(fill=tk.X)
        
        # Header Row
        header = tk.Frame(card, bg=bg_color)
        header.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header, text=icon, font=('Segoe UI Symbol', 14), bg=bg_color).pack(side=tk.LEFT)
        tk.Label(header, text=title, font=('Segoe UI', 12, 'bold'), bg=bg_color, fg=text_color).pack(side=tk.LEFT, padx=10)
        
        # Explanation / Solution Text
        sol_text = ""
        if not is_correct:
            sol_text += f"The correct option is {question['correct_option']}.\n\n"
            
        if question['solution']:
            sol_text += f"Explanation: {question['solution']}"
        else:
            sol_text += "No detailed solution available."
            
        tk.Label(card, text=sol_text, font=('Segoe UI', 11), bg=bg_color, fg=text_color, justify="left", wraplength=700).pack(anchor="w")
            
        # Save Answer
        self.user_answers[self.current_question_index] = selected
        if selected != "N":
            self.question_states[self.current_question_index] = 'answered'
        
        # Change Button to Next
        self.check_btn.configure(text="Next Question →", command=lambda: self.jump_to_question(self.current_question_index + 1), bg=self.secondary_color)

    def next_question(self):
        self.jump_to_question(self.current_question_index + 1)

    def create_stat_card(self, parent, title, value, icon, color):
        """Create a small statistic card for results"""
        card = tk.Frame(parent, bg="white", padx=20, pady=20, highlightbackground="#e2e8f0", highlightthickness=1)
        
        # Icon
        tk.Label(card, text=icon, font=('Segoe UI Symbol', 24), bg="white", fg=color).pack(anchor="w", pady=(0, 5))
        
        # Value
        tk.Label(card, text=value, font=('Segoe UI', 22, 'bold'), bg="white", fg=self.secondary_color).pack(anchor="w")
        
        # Title
        tk.Label(card, text=title, font=('Segoe UI', 10), bg="white", fg=self.text_light).pack(anchor="w")
        
        return card

    def finish_quiz(self):
        # Save last question answer
        if hasattr(self, 'var_answer'):
            self.user_answers[self.current_question_index] = self.var_answer.get()

        self.clear_window()
        
        correct = 0
        wrong = 0
        unanswered = 0
        
        for i, question in enumerate(self.questions):
            answer = self.user_answers.get(i, 'N')
            if answer == 'N':
                unanswered += 1
            elif answer == question['correct_option']:
                correct += 1
            else:
                wrong += 1
                
        total_questions = len(self.questions)
        total_marks = correct
        time_taken = int((datetime.now() - self.start_time).total_seconds() / 60)
        percentage = int((correct / total_questions) * 100) if total_questions > 0 else 0
        
        # INSERT quiz result/score record into Score table - records attempt number, time taken, and performance metrics
        score_id = self.db.save_score(
            self.user['user_id'],
            self.current_exam['exam_id'],
            self.quiz_mode,
            total_marks,
            correct,
            wrong,
            unanswered,
            time_taken
        )
        
        # Save detailed answers - INSERT individual user's answer for each question into UserAnswer table for analytics
        for i, question in enumerate(self.questions):
            ans = self.user_answers.get(i, 'N')
            if ans != 'N':
                self.db.save_user_answer(score_id, question['question_id'], ans, ans == question['correct_option'])
        
        # --- UI Design ---
        
        # Header
        header = tk.Frame(self.root, bg=self.primary_color, height=150)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="Quiz Completed!", font=('Segoe UI', 28, 'bold'), bg=self.primary_color, fg="white").pack(pady=(30, 5))
        tk.Label(header, text=f"Great job finishing the {self.current_exam['exam_name']} exam.", font=('Segoe UI', 12), bg=self.primary_color, fg="#bfdbfe").pack()
        
        # Main Content
        content = tk.Frame(self.root, bg=self.bg_color)
        content.pack(fill=tk.BOTH, expand=True, padx=40, pady=40) # Push content up to overlap heade if using place, but pack is easier
        
        # Score Summary Card (Large)
        score_card = tk.Frame(content, bg="white", padx=40, pady=30, highlightbackground="#e2e8f0", highlightthickness=1)
        score_card.pack(fill=tk.X, pady=(0, 30))
        
        # Score Layout: [Circle/Percentage] [Text Details]
        score_left = tk.Frame(score_card, bg="white")
        score_left.pack(side=tk.LEFT)
        
        score_right = tk.Frame(score_card, bg="white", padx=40)
        score_right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Big Percentage Display
        color = "#10b981" if percentage >= 70 else "#f59e0b" if percentage >= 40 else "#ef4444"
        tk.Label(score_left, text=f"{percentage}%", font=('Segoe UI', 48, 'bold'), bg="white", fg=color).pack()
        tk.Label(score_left, text="Total Score", font=('Segoe UI', 12), bg="white", fg=self.text_light).pack()
        
        # Details
        tk.Label(score_right, text=f"You answered {correct} out of {total_questions} questions correctly.", 
                font=('Segoe UI', 14), bg="white", fg=self.text_color).pack(anchor="w", pady=(0, 10))
        
        time_str = f"{time_taken} minutes" if time_taken > 0 else "Less than a minute"
        tk.Label(score_right, text=f"Time Taken: {time_str}", font=('Segoe UI', 11), bg="white", fg=self.text_light).pack(anchor="w")
        
        # Grid of Stats
        stats_frame = tk.Frame(content, bg=self.bg_color)
        stats_frame.pack(fill=tk.X)
        
        # Stat Cards
        c1 = self.create_stat_card(stats_frame, "Correct Answers", str(correct), "✅", "#10b981")
        c1.grid(row=0, column=0, padx=(0, 20), sticky="nsew")
        
        c2 = self.create_stat_card(stats_frame, "Wrong Answers", str(wrong), "❌", "#ef4444")
        c2.grid(row=0, column=1, padx=(0, 20), sticky="nsew")
        
        c3 = self.create_stat_card(stats_frame, "Unanswered", str(unanswered), "⭕", "#94a3b8")
        c3.grid(row=0, column=2, padx=0, sticky="nsew")
        
        stats_frame.grid_columnconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(1, weight=1)
        stats_frame.grid_columnconfigure(2, weight=1)
        
        # Action Buttons (Fixed Footer)
        footer = tk.Frame(self.root, bg="white", height=80, pady=15, padx=40)
        footer.pack(side=tk.BOTTOM, fill=tk.X)
        footer.pack_propagate(False)
        
        tk.Button(footer, text="Return to Dashboard", font=('Segoe UI', 11, 'bold'), 
                 bg=self.primary_color, fg="white", bd=0, padx=30, pady=12, 
                 command=self.show_main_menu, cursor="hand2").pack(side=tk.RIGHT)
                 
        tk.Button(footer, text="Retry Exam", font=('Segoe UI', 11), 
                 bg="white", fg=self.text_color, bd=0, padx=30, pady=12, 
                 command=lambda: self.start_quiz(self.quiz_mode), cursor="hand2").pack(side=tk.RIGHT, padx=20)

    def show_history(self):
        self.clear_window()
        # Header
        header = tk.Frame(self.root, bg="white", height=80, padx=40)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Button(header, text="← Back", font=('Segoe UI', 11), bg="white", fg=self.text_light, bd=0, cursor="hand2", 
                 command=self.show_main_menu).pack(side=tk.LEFT)
        tk.Label(header, text="Attempt History", font=('Segoe UI', 20, 'bold'), bg="white", fg=self.secondary_color).pack(side=tk.LEFT, padx=30)
        
        content = tk.Frame(self.root, bg=self.bg_color)
        content.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        # Fetch all quiz attempts/scores for the current user from database
        scores = self.db.get_user_scores(self.user['user_id'])
        if not scores:
            tk.Label(content, text="No quiz history found.", font=('Segoe UI', 14), bg=self.bg_color, fg=self.text_light).pack(pady=50)
            return

        card = tk.Frame(content, bg="white", padx=20, pady=20, highlightbackground="#e2e8f0", highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)
        columns = ("Exam", "Mode", "Attempt", "Score", "Date")
        tree = ttk.Treeview(card, columns=columns, show='headings', height=15)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center")
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll = ttk.Scrollbar(card, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        for s in scores:
            tree.insert("", tk.END, values=(s['exam_name'], s['mode'], s['attempt_number'], f"{s['total_marks']}", s['attempt_date']))

    def show_analytics(self):
        self.clear_window()
        header = tk.Frame(self.root, bg="white", height=80, padx=40)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Button(header, text="← Back", font=('Segoe UI', 11), bg="white", fg=self.text_light, bd=0, cursor="hand2", 
                 command=self.show_main_menu).pack(side=tk.LEFT)
        tk.Label(header, text="Performance Analytics", font=('Segoe UI', 20, 'bold'), bg="white", fg=self.secondary_color).pack(side=tk.LEFT, padx=30)
        
        content = tk.Frame(self.root, bg=self.bg_color)
        content.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        # Fetch performance analytics - subject-wise accuracy and attempt statistics from database
        stats = self.db.get_subject_performance(self.user['user_id'])
        
        if not stats:
            tk.Label(content, text="Take some quizzes to see your subject-wise performance analysis!", 
                    font=('Segoe UI', 14), bg=self.bg_color, fg=self.text_light).pack(pady=50)
            return

        dash = tk.Frame(content, bg=self.bg_color)
        dash.pack(fill=tk.BOTH, expand=True)
        
        def create_stat_section(parent, title, data, color):
            frame = tk.LabelFrame(parent, text=f" {title} ", font=('Segoe UI', 12, 'bold'), bg="white", fg=color, padx=20, pady=20)
            frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
            for item in data:
                row = tk.Frame(frame, bg="white", pady=10)
                row.pack(fill=tk.X)
                tk.Label(row, text=item['subject_name'], font=('Segoe UI', 11, 'bold'), bg="white", fg=self.text_color).pack(side=tk.LEFT)
                tk.Label(row, text=f"{item['accuracy']}%", font=('Segoe UI', 11, 'bold'), bg="white", fg=color).pack(side=tk.RIGHT)
                pb = tk.Frame(frame, bg="#e2e8f0", height=8)
                pb.pack(fill=tk.X, pady=(0, 15))
                tk.Frame(pb, bg=color, height=8, width=int(item['accuracy']*2)).pack(side=tk.LEFT)

        create_stat_section(dash, "Strong Subjects (>=75%)", [s for s in stats if s['accuracy'] >= 75], "#10b981")
        create_stat_section(dash, "Needs Improvement (<50%)", [s for s in stats if s['accuracy'] < 50], "#ef4444")

    def show_db_explorer(self):
        self.clear_window()
        header = tk.Frame(self.root, bg="white", height=80, padx=40)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Button(header, text="← Back", font=('Segoe UI', 11), bg="white", fg=self.text_light, bd=0, cursor="hand2", 
                 command=self.show_main_menu).pack(side=tk.LEFT)
        tk.Label(header, text="DBMS Explorer", font=('Segoe UI', 20, 'bold'), bg="white", fg=self.secondary_color).pack(side=tk.LEFT, padx=30)
        
        main_f = tk.Frame(self.root, bg=self.bg_color)
        main_f.pack(fill=tk.BOTH, expand=True)
        sb = tk.Frame(main_f, bg="white", width=220, highlightthickness=1, highlightbackground="#e2e8f0")
        sb.pack(side=tk.LEFT, fill=tk.Y)
        sb.pack_propagate(False)
        
        da = tk.Frame(main_f, bg=self.bg_color, padx=30, pady=30)
        da.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        def load_tbl(n):
            for w in da.winfo_children(): w.destroy()
            # Fetch table schema (column definitions) and actual data from database for DBMS exploration
            info = self.db.get_table_info(n)
            data = self.db.get_table_data(n)
            tk.Label(da, text=f"Table: {n}", font=('Segoe UI', 14, 'bold'), bg=self.bg_color).pack(anchor="w")
            
            tree_f = tk.Frame(da, bg="white", pady=10)
            tree_f.pack(fill=tk.BOTH, expand=True)
            cols = [c['name'] for c in info]
            tr = ttk.Treeview(tree_f, columns=cols, show='headings')
            for c in cols: tr.heading(c, text=c); tr.column(c, width=80)
            for r in data: tr.insert("", tk.END, values=[r[c] for c in cols])
            tr.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            sc = ttk.Scrollbar(tree_f, orient="vertical", command=tr.yview)
            tr.configure(yscrollcommand=sc.set); sc.pack(side=tk.RIGHT, fill=tk.Y)

        tk.Label(sb, text="Tables", font=('Segoe UI', 10, 'bold'), bg="white", pady=10).pack()
        # Retrieve list of all database tables from sqlite_master (system catalog)
        for t in self.db.get_all_tables():
            tk.Button(sb, text=t['name'], font=('Segoe UI', 10), bg="white", bd=0, padx=20, pady=8, anchor="w",
                     cursor="hand2", command=lambda n=t['name']: load_tbl(n)).pack(fill=tk.X)

    def show_about(self):
        self.clear_window()
        
        # Header (Consistent Top Bar)
        header = tk.Frame(self.root, bg="white", height=80, padx=40)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # Back Button
        tk.Button(header, text="← Back", font=('Segoe UI', 11), bg="white", fg=self.text_light, bd=0, cursor="hand2", 
                 command=self.show_main_menu).pack(side=tk.LEFT)
        
        # Content Container
        content = tk.Frame(self.root, bg=self.bg_color)
        content.pack(fill=tk.BOTH, expand=True) # expand=True center aligns if we use place, or pack allows stacking
        
        # About Card Centered
        card = tk.Frame(content, bg="white", padx=50, pady=50, highlightbackground="#e2e8f0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.6)
        
        # App Branding
        if self.logo_image:
            tk.Label(card, image=self.logo_medium, bg="white").pack(pady=(0, 20))
            
        tk.Label(card, text="TEST ARENA", font=('Segoe UI', 32, 'bold'), bg="white", fg=self.primary_color).pack()
        tk.Label(card, text="Version 1.0", font=('Segoe UI', 10, 'bold'), bg="#f1f5f9", fg=self.text_light, padx=12, pady=4).pack(pady=(0, 20))
        
        # Description
        desc = ("Test Arena is a comprehensive assessment platform designed to help students "
               "excel in competitive exams. With realistic exam simulations and detailed "
               "performance analytics, we make preparation smarter and more effective.")
        tk.Label(card, text=desc, font=('Segoe UI', 11), bg="white", fg=self.text_color, wraplength=500, justify="center").pack(pady=(0, 30))
        
        # Features Grid (2x2)
        features_frame = tk.Frame(card, bg="white")
        features_frame.pack()
        
        features = [
            ("⚡", "Real-time Exam Simulation"),
            ("📊", "Detailed Performance Analytics"),
            ("🎯", "Topic-wise Practice Mode"),
            ("📱", "Responsive User Interface")
        ]
        
        for i, (icon, text) in enumerate(features):
            row = i // 2
            col = i % 2
            f_item = tk.Frame(features_frame, bg="white", padx=20, pady=10)
            f_item.grid(row=row, column=col, sticky="w")
            
            tk.Label(f_item, text=icon, font=('Segoe UI Symbol', 14), bg="white").pack(side=tk.LEFT)
            tk.Label(f_item, text=text, font=('Segoe UI', 10, 'bold'), bg="white", fg=self.secondary_color).pack(side=tk.LEFT, padx=10)
            
        # Footer / Credits
        tk.Label(card, text="Developed as a DBMS Project", font=('Segoe UI', 9), bg="white", fg=self.text_light).pack(side=tk.BOTTOM, pady=(40, 0))


if __name__ == "__main__":
    app = QuizApp()
    app.start()
