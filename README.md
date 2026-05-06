# TD Bank Customer Profiling Chatbot - POC

A human-like chatbot for bank customer profiling and personalized offer recommendations.

## Features

- **Natural Conversation Flow**: Friendly, human-like interaction that guides customers through profiling
- **Customer Profiling**: Collects and analyzes customer data including:
  - Name and gender detection
  - Age calculation from date of birth
  - Income group categorization
  - Debt-to-income ratio calculation
  - Employment status
  - Savings status
- **Customer Segmentation**: Creates detailed customer segments based on collected data
- **Personalized Offers**: Recommends banking products based on customer profile
- **Modern Web Interface**: Clean, responsive chat UI with real-time messaging

## Tech Stack

- **Backend**: Python/Flask
- **Frontend**: HTML/CSS/JavaScript
- **CORS**: Flask-CORS for cross-origin requests

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the Flask server:
```bash
python app.py
```

3. Open `templates/index.html` in your web browser

## How It Works

1. **Greeting**: Bot welcomes the customer and starts the conversation
2. **Data Collection**: Bot asks friendly questions to collect:
   - Name
   - Date of birth
   - Annual income
   - Monthly housing costs
   - Employment status
   - Savings status
3. **Profiling**: System analyzes the data and creates customer segments
4. **Recommendations**: Bot provides personalized banking product recommendations
5. **Follow-up**: Bot can answer questions and help schedule appointments

## Customer Segmentation

The system categorizes customers into segments based on:
- **Age Groups**: Young Adult, Young Professional, Middle Age, Pre-Retirement, Senior
- **Income Groups**: Low Income, Lower Middle Income, Middle Income, Upper Middle Income, High Income
- **Gender**: Detected from name (basic implementation)

## Offer Categories

- Credit Cards (Cash Back, Premium)
- Savings Accounts (High Interest, First Class)
- Investment Products
- Retirement Accounts
- Premium Banking Packages
- Credit Building Programs

## Future Enhancements

- Integration with actual banking systems
- Advanced AI/ML for better profiling
- Multi-language support
- Voice interaction
- Mobile app
- Real-time account integration
- Advanced analytics dashboard

## API Endpoints

- `POST /api/chat` - Send chat messages
- `GET /api/profile` - Get current customer profile
- `POST /api/reset` - Reset conversation

## Notes

This is a POC (Proof of Concept) for demonstration purposes. The gender detection is basic and should be replaced with a proper library in production. All data is stored in memory and resets when the server restarts.
