from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
import re
import ollama
import uuid
import json
import os
import pandas as pd

app = Flask(__name__, template_folder='templates')
CORS(app)

# Customer profiling logic
class CustomerProfiler:
    def __init__(self):
        self.customer_data = {}
        self.conversation_state = "greeting"
        self.questions_asked = []
        self.user_id = str(uuid.uuid4())
        self.output_folder = "output"
        
        # Create output folder if it doesn't exist
        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)
    
    def get_age_from_dob(self, dob_str):
        """Calculate age from date of birth string (YYYY-MM-DD)"""
        try:
            dob = datetime.strptime(dob_str, "%Y-%m-%d")
            today = datetime.now()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            return age
        except:
            return None
    
    def determine_gender(self, name):
        """Gender detection based on name - lists can be populated for better customization"""
        # These lists can be populated based on user input or data for better customized offerings
        female_names = []
        male_names = []
        
        name_lower = name.lower().split()[0]
        if name_lower in female_names:
            return 'Female'
        elif name_lower in male_names:
            return 'Male'
        else:
            return 'Unknown'
    
    def determine_income_group(self, annual_income):
        """Categorize income into groups"""
        if annual_income < 30000:
            return 'Low Income'
        elif annual_income < 60000:
            return 'Lower Middle Income'
        elif annual_income < 100000:
            return 'Middle Income'
        elif annual_income < 150000:
            return 'Upper Middle Income'
        else:
            return 'High Income'
    
    def determine_age_group(self, age):
        """Categorize age into groups"""
        if age < 25:
            return 'Young Adult (18-24)'
        elif age < 35:
            return 'Young Professional (25-34)'
        elif age < 50:
            return 'Middle Age (35-49)'
        elif age < 65:
            return 'Pre-Retirement (50-64)'
        else:
            return 'Senior (65+)'
    
    def calculate_debt_to_income_ratio(self, annual_income, monthly_housing):
        """Calculate debt-to-income ratio based on housing costs"""
        monthly_income = annual_income / 12
        if monthly_income > 0:
            return (monthly_housing / monthly_income) * 100
        return 0
    
    def create_customer_segment(self):
        """Create customer segment based on all collected data"""
        age = self.customer_data.get('age', 0)
        income = self.customer_data.get('annual_income', 0)
        gender = self.customer_data.get('gender', 'Unknown')
        income_group = self.determine_income_group(income)
        age_group = self.determine_age_group(age)
        
        # Create segment
        segment = f"{age_group} - {income_group}"
        if gender != 'Unknown':
            segment += f" - {gender}"
        
        self.customer_data['segment'] = segment
        self.customer_data['income_group'] = income_group
        self.customer_data['age_group'] = age_group
        
        return segment
    
    def get_personalized_offers(self):
        """Generate personalized offers based on customer profile"""
        segment = self.customer_data.get('segment', '')
        income_group = self.customer_data.get('income_group', '')
        age_group = self.customer_data.get('age_group', '')
        has_savings = self.customer_data.get('has_savings', False)
        employment_status = self.customer_data.get('employment_status', '')
        
        offers = []
        
        # Age-based offers
        if 'Young Adult' in age_group or 'Young Professional' in age_group:
            offers.append({
                'type': 'Credit Card',
                'name': 'TD Cash Back Credit Card',
                'description': 'Great for beginners with 1% cash back on all purchases and no annual fee',
                'priority': 'High'
            })
            offers.append({
                'type': 'Savings Account',
                'name': 'TD First Class Savings',
                'description': 'Start saving early with our premium interest rate for young professionals',
                'priority': 'Medium'
            })
        
        elif 'Middle Age' in age_group or 'Pre-Retirement' in age_group:
            offers.append({
                'type': 'Investment',
                'name': 'TD Direct Investing',
                'description': 'Grow your wealth with our comprehensive investment options',
                'priority': 'High'
            })
            if not has_savings:
                offers.append({
                    'type': 'Savings Account',
                    'name': 'TD High Interest Savings Account',
                    'description': 'Maximize your savings with our competitive interest rates',
                    'priority': 'High'
                })
        
        elif 'Senior' in age_group:
            offers.append({
                'type': 'Retirement Account',
                'name': 'TD Retirement Savings Account',
                'description': 'Secure your retirement with tax-advantaged savings options',
                'priority': 'High'
            })
            offers.append({
                'type': 'Account',
                'name': 'TD Senior Account',
                'description': 'Special benefits including no monthly fees and unlimited transactions',
                'priority': 'Medium'
            })
        
        # Income-based offers
        if 'High Income' in income_group or 'Upper Middle Income' in income_group:
            offers.append({
                'type': 'Premium Banking',
                'name': 'TD Premium Banking Package',
                'description': 'Exclusive benefits including priority service, premium credit cards, and investment advice',
                'priority': 'High'
            })
        
        elif 'Low Income' in income_group or 'Lower Middle Income' in income_group:
            offers.append({
                'type': 'Account',
                'name': 'TD Everyday Account',
                'description': 'No minimum balance and low monthly fees - perfect for everyday banking',
                'priority': 'High'
            })
            offers.append({
                'type': 'Credit Building',
                'name': 'TD Credit Builder Program',
                'description': 'Build or improve your credit score with our guided program',
                'priority': 'Medium'
            })
        
        # Employment-based offers
        if employment_status == 'Employed':
            offers.append({
                'type': 'Direct Deposit',
                'name': 'TD Direct Deposit Bonus',
                'description': 'Get $50 when you set up direct deposit to your TD account',
                'priority': 'Medium'
            })
        
        # Remove duplicates and prioritize
        seen = set()
        unique_offers = []
        for offer in offers:
            key = (offer['name'], offer['type'])
            if key not in seen:
                seen.add(key)
                unique_offers.append(offer)
        
        return unique_offers[:4]  # Return top 4 offers
    
    def export_to_json(self):
        """Export customer data to JSON file"""
        try:
            # Add user_id and timestamp to the data
            export_data = self.customer_data.copy()
            export_data['user_id'] = self.user_id
            export_data['timestamp'] = datetime.now().isoformat()
            
            # Create filename with user_id
            filename = f"{self.output_folder}/customer_{self.user_id}.json"
            
            # Write to JSON file
            with open(filename, 'w') as f:
                json.dump(export_data, f, indent=4)
            
            print(f"Data exported to JSON: {filename}")
            return filename
        except Exception as e:
            print(f"Error exporting to JSON: {e}")
            return None
    
    def export_to_excel(self):
        """Export customer data to Excel file"""
        try:
            # Add user_id and timestamp to the data
            export_data = self.customer_data.copy()
            export_data['user_id'] = self.user_id
            export_data['timestamp'] = datetime.now().isoformat()
            
            # Create DataFrame
            df = pd.DataFrame([export_data])
            
            # Create filename with user_id
            filename = f"{self.output_folder}/customer_{self.user_id}.xlsx"
            
            # Write to Excel file
            df.to_excel(filename, index=False, engine='openpyxl')
            
            print(f"Data exported to Excel: {filename}")
            return filename
        except Exception as e:
            print(f"Error exporting to Excel: {e}")
            return None
    
    def process_message(self, user_message):
        """Process user message and generate appropriate response"""
        user_message = user_message.strip().lower()
        
        # Greeting state
        if self.conversation_state == "greeting":
            self.conversation_state = "ask_name"
            return {
                "response": "Hello! Welcome to TD Bank! I'm here to help you find the perfect banking solutions for your needs. To get started, may I know your name?",
                "state": "ask_name"
            }
        
        # Ask name state
        elif self.conversation_state == "ask_name":
            name = user_message.title()
            self.customer_data['name'] = name
            self.customer_data['gender'] = self.determine_gender(name)
            self.conversation_state = "ask_dob"
            return {
                "response": f"Nice to meet you, {name}! It's great to have you here. To help me serve you better, could you please share your date of birth? (Please use YYYY-MM-DD format, for example: 1990-05-15)",
                "state": "ask_dob"
            }
        
        # Ask DOB state
        elif self.conversation_state == "ask_dob":
            # Validate DOB format
            dob_match = re.match(r'^\d{4}-\d{2}-\d{2}$', user_message)
            if not dob_match:
                return {
                    "response": "I need the date in YYYY-MM-DD format. For example, if you were born on May 15, 1990, please enter: 1990-05-15. Could you try again?",
                    "state": "ask_dob"
                }
            
            age = self.get_age_from_dob(user_message)
            if age is None or age < 18 or age > 120:
                return {
                    "response": "That doesn't seem like a valid date of birth. Please make sure you're using YYYY-MM-DD format and that you're at least 18 years old. Could you try again?",
                    "state": "ask_dob"
                }
            
            self.customer_data['dob'] = user_message
            self.customer_data['age'] = age
            self.conversation_state = "ask_income"
            return {
                "response": f"Thank you! Now, to help me understand your financial situation better, could you please share your total gross annual income before tax? (For example: 50000 for $50,000)",
                "state": "ask_income"
            }
        
        # Ask income state
        elif self.conversation_state == "ask_income":
            try:
                income = float(re.sub(r'[^0-9.]', '', user_message))
                if income < 0 or income > 10000000:
                    return {
                        "response": "That doesn't seem like a valid income amount. Please enter your annual income as a number (for example: 50000 for $50,000).",
                        "state": "ask_income"
                    }
                
                self.customer_data['annual_income'] = income
                self.conversation_state = "ask_housing"
                return {
                    "response": f"Got it! Now, could you please tell me about your monthly housing costs? This includes rent or mortgage payments. (For example: 1500 for $1,500)",
                    "state": "ask_housing"
                }
            except:
                return {
                    "response": "I couldn't understand that number. Please enter your annual income as a number (for example: 50000 for $50,000).",
                    "state": "ask_income"
                }
        
        # Ask housing state
        elif self.conversation_state == "ask_housing":
            try:
                housing = float(re.sub(r'[^0-9.]', '', user_message))
                if housing < 0 or housing > 100000:
                    return {
                        "response": "That doesn't seem like a valid housing cost. Please enter your monthly rent or mortgage as a number (for example: 1500 for $1,500).",
                        "state": "ask_housing"
                    }
                
                self.customer_data['monthly_housing'] = housing
                self.customer_data['debt_to_income_ratio'] = self.calculate_debt_to_income_ratio(
                    self.customer_data['annual_income'], housing
                )
                self.conversation_state = "ask_employment"
                return {
                    "response": "Perfect! Almost there. Could you please tell me your current employment status? (For example: Employed, Self-employed, Student, Retired, or Unemployed)",
                    "state": "ask_employment"
                }
            except:
                return {
                    "response": "I couldn't understand that number. Please enter your monthly housing cost as a number (for example: 1500 for $1,500).",
                    "state": "ask_housing"
                }
        
        # Ask employment state
        elif self.conversation_state == "ask_employment":
            employment_options = ['employed', 'self-employed', 'student', 'retired', 'unemployed']
            employment = user_message
            
            # Check if the response matches any option
            matched = False
            for option in employment_options:
                if option in employment:
                    employment = option.title()
                    matched = True
                    break
            
            if not matched:
                return {
                    "response": "I need to know your employment status. Please choose from: Employed, Self-employed, Student, Retired, or Unemployed.",
                    "state": "ask_employment"
                }
            
            self.customer_data['employment_status'] = employment
            self.conversation_state = "ask_savings"
            return {
                "response": "Great! One last question - do you currently have any savings set aside? (Please answer with Yes or No)",
                "state": "ask_savings"
            }
        
        # Ask savings state
        elif self.conversation_state == "ask_savings":
            if 'yes' in user_message:
                self.customer_data['has_savings'] = True
            elif 'no' in user_message:
                self.customer_data['has_savings'] = False
            else:
                return {
                    "response": "Please answer with either Yes or No.",
                    "state": "ask_savings"
                }
            
            # Create customer segment
            segment = self.create_customer_segment()
            
            # Get personalized offers
            offers = self.get_personalized_offers()
            
            # Export data to JSON and Excel
            json_file = self.export_to_json()
            excel_file = self.export_to_excel()
            
            self.conversation_state = "complete"
            
            # Build response with offers
            response = f"Thank you so much for sharing that information, {self.customer_data['name']}! I've created your profile and found some great options for you.\n\n"
            response += f"**Your Profile:**\n"
            response += f"- Age Group: {self.customer_data['age_group']}\n"
            response += f"- Income Group: {self.customer_data['income_group']}\n"
            response += f"- Segment: {segment}\n\n"
            response += f"**Based on your profile, here are my personalized recommendations for you:**\n\n"
            
            for i, offer in enumerate(offers, 1):
                response += f"{i}. **{offer['name']}** ({offer['type']})\n"
                response += f"   {offer['description']}\n"
                response += f"   Priority: {offer['priority']}\n\n"
            
            response += f"Would you like me to explain any of these offers in more detail, or do you have any questions about banking with TD?"
            
            return {
                "response": response,
                "state": "complete",
                "customer_profile": self.customer_data,
                "offers": offers
            }
        
        # Complete state - handle follow-up questions
        elif self.conversation_state == "complete":
            if 'explain' in user_message or 'more detail' in user_message or 'tell me more' in user_message:
                return {
                    "response": "I'd be happy to explain! Our offers are designed to match your specific financial situation. Based on your profile as a " + self.customer_data['segment'] + ", these products offer the best value and features for your needs. Would you like to schedule an appointment with a banking advisor to discuss these options further?",
                    "state": "complete"
                }
            elif 'question' in user_message or 'help' in user_message:
                return {
                    "response": "Of course! I'm here to help. What would you like to know more about? I can explain our banking products, account options, or any other questions you might have about TD Bank.",
                    "state": "complete"
                }
            elif 'appointment' in user_message or 'advisor' in user_message or 'schedule' in user_message:
                return {
                    "response": "Excellent choice! I can help you schedule an appointment with one of our experienced banking advisors. They can provide personalized guidance and help you choose the best products. Would you prefer to visit a branch or have a phone consultation?",
                    "state": "complete"
                }
            else:
                return {
                    "response": "I'm here to help! Is there anything specific about our banking products or services you'd like to know more about? Or would you like to schedule an appointment with an advisor?",
                    "state": "complete"
                }
        
        return {
            "response": "I'm here to help! Please let me know how I can assist you today.",
            "state": self.conversation_state
        }

# Global profiler instance
profiler = CustomerProfiler()

@app.route('/')
def index():
    """Serve the chat interface"""
    return render_template('index.html')

@app.route('/api/init', methods=['GET'])
def init_chat():
    """Initialize chat with greeting message"""
    # Ensure profiler is in greeting state
    profiler.conversation_state = "greeting"
    result = profiler.process_message('')
    return jsonify(result)

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    data = request.json
    user_message = data.get('message', '')
    
    # Reset conversation if requested
    if data.get('reset', False):
        global profiler
        profiler = CustomerProfiler()
    
    # Process the message
    result = profiler.process_message(user_message)
    
    return jsonify(result)

@app.route('/api/profile', methods=['GET'])
def get_profile():
    """Get current customer profile"""
    return jsonify(profiler.customer_data)

@app.route('/api/reset', methods=['POST'])
def reset_conversation():
    """Reset the conversation"""
    global profiler
    profiler = CustomerProfiler()
    return jsonify({"status": "success", "message": "Conversation reset"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
