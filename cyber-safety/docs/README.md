# Cyber Safety Awareness Module

A comprehensive web application for cybersecurity education and awareness, built with React frontend and FastAPI backend.

## 🚀 Features

### Backend (FastAPI)
- **Safety Tips API**: Categorized cybersecurity tips with priority levels
- **Cyber Laws Database**: Country-wise cyber crime laws and punishments
- **Interactive Quiz System**: Gamified learning with scoring and badges
- **Safety Alerts**: Real-time security alerts and warnings
- **MongoDB/JSON Storage**: Flexible data storage with fallback support

### Frontend (React + TypeScript)
- **Responsive Design**: Mobile-friendly interface with Tailwind CSS
- **Interactive Components**: Animated cards, modals, and transitions
- **Gamified Learning**: Quiz system with badges and progress tracking
- **Real-time Updates**: Live alerts and notifications
- **Accessibility**: Screen reader support and keyboard navigation

## 📁 Project Structure

```
cyber-safety/
├── backend/
│   ├── main.py                 # FastAPI server entry point
│   ├── database.py             # MongoDB/JSON storage manager
│   ├── models.py               # Pydantic data models
│   ├── routes/
│   │   └── tips_routes.py      # API endpoints
│   ├── services/
│   │   └── tips_service.py     # Business logic
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.tsx             # Main React app
│   │   ├── pages/              # Page components
│   │   │   ├── Home.tsx        # Landing page
│   │   │   ├── Tips.tsx        # Safety tips page
│   │   │   ├── Awareness.tsx   # Training modules
│   │   │   ├── Laws.tsx        # Cyber laws page
│   │   │   └── Quiz.tsx        # Interactive quiz
│   │   └── components/         # Reusable components
│   │       ├── Navbar.tsx
│   │       ├── Footer.tsx
│   │       ├── TipCard.tsx
│   │       └── AlertBanner.tsx
│   ├── package.json            # Node.js dependencies
│   └── tailwind.config.js      # Tailwind CSS config
└── docs/
    └── README.md               # This file
```

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- MongoDB (optional, JSON fallback available)

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd cyber-safety/backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the server**
   ```bash
   python main.py
   ```
   
   The API will be available at `http://localhost:8001`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd cyber-safety/frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```
   
   The app will be available at `http://localhost:3000`

## 🔧 API Endpoints

### Safety Tips
- `GET /api/tips` - Get all safety tips
- `GET /api/tips?category={category}` - Filter by category
- `GET /api/tips/categories` - Get available categories
- `GET /api/tips/featured` - Get high-priority tips

### Cyber Laws
- `GET /api/laws` - Get all cyber laws
- `GET /api/laws?country={country}` - Filter by country
- `GET /api/laws/countries` - Get available countries

### Quiz System
- `GET /api/quiz` - Get quiz questions
- `POST /api/quiz/submit` - Submit quiz answers
- `GET /api/quiz/categories` - Get quiz categories

### Safety Alerts
- `GET /api/alerts` - Get active safety alerts
- `GET /api/alerts/critical` - Get critical alerts only

### Statistics
- `GET /api/stats` - Get overall module statistics

## 🎯 User Flow

1. **Home Page**: Welcome screen with feature overview and statistics
2. **Safety Tips**: Browse categorized cybersecurity tips with search and filtering
3. **Awareness Training**: Interactive modules covering common fraud types
4. **Cyber Laws**: Country-wise legal information and reporting portals
5. **Quiz**: Gamified assessment with scoring and badge system

## 🏆 Quiz Badge System

- **Cyber Security Expert** (90%+): Outstanding cybersecurity knowledge
- **Cyber Smart** (75-89%): Good cybersecurity awareness
- **Cyber Aware** (60-74%): Basic cybersecurity understanding
- **Needs Practice** (40-59%): Requires improvement
- **Cyber Beginner** (<40%): Starting cybersecurity journey

## 🎨 Design Features

- **Responsive Layout**: Works on desktop, tablet, and mobile
- **Dark/Light Mode**: Automatic theme detection
- **Smooth Animations**: Framer Motion for enhanced UX
- **Loading States**: Skeleton screens and spinners
- **Error Handling**: User-friendly error messages
- **Accessibility**: WCAG 2.1 compliant

## 🔒 Security Features

- **Input Validation**: Pydantic models for API validation
- **CORS Protection**: Configured for specific origins
- **Rate Limiting**: Prevents API abuse
- **Data Sanitization**: Clean user inputs
- **Secure Headers**: Security-focused HTTP headers

## 📊 Sample Data

The application includes sample data for:
- 5+ safety tips across different categories
- Cyber laws from India, USA, UK
- 10+ quiz questions with explanations
- Real-time safety alerts

## 🚀 Deployment

### Backend Deployment
```bash
# Using uvicorn for production
uvicorn main:app --host 0.0.0.0 --port 8001 --workers 4
```

### Frontend Deployment
```bash
# Build for production
npm run build

# Serve static files
npm run preview
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is part of the ScamGuard fraud detection and prevention system.

## 🆘 Support

For support and questions:
- Check the API documentation at `http://localhost:8001/docs`
- Review the component documentation in the code
- Contact the development team

## 🔄 Future Enhancements

- [ ] User authentication and profiles
- [ ] Progress tracking and analytics
- [ ] Multi-language support
- [ ] Advanced quiz categories
- [ ] Real-time threat intelligence
- [ ] Mobile app version
- [ ] Integration with external security APIs
- [ ] Downloadable certificates
- [ ] Community features and forums
