# 🏠 House Price Prediction System

A professional machine learning application built with **Streamlit** that predicts house prices using Linear Regression. This project features a beautiful login system, responsive UI, and comprehensive analytics.

## ✨ Features

### 🔐 Authentication System (NEW! 🆕)
- **Beautiful Sign Up Page**: Create new account with professional UI
- **Beautiful Sign In Page**: Secure login with password hashing
- **Account Creation**: Easy registration with validation
- **Persistent Storage**: Credentials saved in users.json
- **Demo Mode**: Quick access for testing without account
- **User Profile**: Display logged-in user information in sidebar
- **Secure Logout**: Session termination with data safety
- **Password Hashing**: SHA-256 encryption for security

### 🎨 Professional UI Design
- **Beautiful Login Page**: Gradient backgrounds and modern styling
- **Responsive Sidebar**: Blue gradient theme with quick summary stats
- **Modern Metrics**: Card-based metric display with icons
- **Tab Navigation**: Organized interface with 4 main sections
- **Custom CSS**: Professional color scheme and animations

### 🔮 Prediction Features
- **Real-time Predictions**: Get instant house price estimates
- **Multiple Inputs**: Square footage, bedrooms, bathrooms
- **Price Breakdown**: Per sqft analysis and category classification
- **Price Tiers**: Budget 💚 | Mid-Range 💛 | Premium 🧡 | Luxury 💎

### 📊 Analytics & Insights
- **Model Performance**: R², MAE, RMSE metrics
- **Visualizations**: Correlation and prediction accuracy charts
- **Detailed Analysis**: Performance explanation and model details

## 🚀 Quick Start

### Installation

1. **Clone/Download** the project files
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## � Documentation Files

- **README.md** - This file, complete project overview
- **SETUP_GUIDE.md** - Installation and troubleshooting guide
- **SIGNUP_SIGNIN_GUIDE.md** - 🆕 Detailed account creation and login guide
- **FEATURE_SUMMARY.md** - Complete feature descriptions
- **PROJECT_COMPLETION_CHECKLIST.md** - Verification checklist

## �🔐 Login Credentials & Account Creation

### 🆕 Create Your Own Account
1. Click **"✍️ Sign Up"** on the login page
2. Enter username (minimum 3 characters)
3. Enter password (minimum 6 characters)
4. Confirm password
5. Click **"✍️ Create Account"**
6. ✅ Account saved! Now sign in with your credentials

### Pre-made Demo Accounts
| Username | Password | Purpose |
|----------|----------|---------|
| `demo` | `demo123` | General demo user |
| `admin` | `admin123` | Administrator |
| `user` | `user123` | Regular user |

### Quick Demo Access
- Click **"👤 Demo"** button for instant access without credentials

### Account Storage
- Credentials are stored in `users.json`
- Passwords are securely hashed (SHA-256)
- New accounts persist between sessions

## 📁 Project Structure

```
Task 1 internship/
├── app.py                    # Main application file
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── datasets/
│   └── train.csv            # Training data
├── models/
│   ├── model.pkl            # Trained ML model
│   ├── scaler.pkl           # Feature scaler
│   └── metrics.json         # Model performance metrics
└── images/
    ├── correlation.png      # Feature correlation chart
    └── actual_vs_predicted.png  # Model accuracy visualization
```

## 🏗️ Project Architecture

### Technology Stack
- **Backend**: Python 3.8+
- **ML Framework**: Scikit-learn (Linear Regression)
- **Web Framework**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Visualization**: Matplotlib, Seaborn

### Model Details
- **Algorithm**: Linear Regression
- **Training Set**: 1,168 houses
- **Testing Set**: 292 houses
- **Features**: Square Footage, Bedrooms, Full Bathrooms, Half Bathrooms
- **Performance**: ~R² 0.75+ (check Model Performance tab)

## 🎯 How to Use

### Step 1: Login
1. Run the application: `streamlit run app.py`
2. Enter credentials (or use Demo mode)
3. Click "🔓 Login" or "👤 Demo Mode"

### Step 2: Make a Prediction
1. Use the **Sidebar** to enter house details:
   - 📐 Square Footage (500-5000 sqft)
   - 🛏️ Number of Bedrooms (1-6)
   - 🚿 Full Bathrooms (1-4)
   - 🚽 Half Bathrooms (0-2)
2. Click **"🔮 Predict Price"** button

### Step 3: View Results
- **Predicted Price**: Estimated house value in USD
- **Price per sqft**: Cost per square foot
- **Price Category**: Budget/Mid-Range/Premium/Luxury tier

### Step 4: Explore Analytics
- **📊 Model Performance**: View accuracy metrics
- **📈 Visualizations**: See correlation and prediction charts
- **ℹ️ About**: Learn more about the project

## 🎨 UI Customization

### Color Scheme
- **Primary**: Purple (#667eea)
- **Secondary**: Dark Blue (#1e3c72)
- **Gradient**: Modern linear gradients throughout
- **Text**: High contrast for readability

### Responsive Design
- Adapts to all screen sizes
- Mobile-friendly layout
- Touch-optimized buttons and inputs

## 🔒 Security Features

- **Password Hashing**: SHA-256 encryption
- **Session State**: Secure user session management
- **Input Validation**: Type checking and bounds validation
- **Error Handling**: Graceful error messages

## 📊 Model Performance

The Linear Regression model achieves:
- **R² Score**: High coefficient of determination
- **MAE**: Low mean absolute error
- **RMSE**: Minimized prediction variance
- **Accuracy**: Suitable for real estate valuation

## 🛠️ Troubleshooting

### Issue: "Model not found! Error"
- **Solution**: Ensure `models/model.pkl` and `models/scaler.pkl` exist in the models folder

### Issue: Images not appearing
- **Solution**: Place visualization images in the `/images` folder

### Issue: Login not working
- **Solution**: Use demo credentials or restart the app

## 📝 Customization Guide

### Change Login Credentials
Edit the `verify_credentials()` function in `app.py`:
```python
users = {
    "your_username": hash_password("your_password"),
    "admin": hash_password("admin123"),
}
```

### Modify Color Scheme
Update the custom CSS in the `<style>` section at the top of `app.py`

### Add More Features
The tabs structure makes it easy to add new analysis sections

## 🎓 For Internship Evaluation

This project demonstrates:
- ✅ **Machine Learning**: Linear Regression implementation
- ✅ **Web Development**: Streamlit UI/UX design
- ✅ **Authentication**: Secure user session management
- ✅ **Data Processing**: Pandas and NumPy operations
- ✅ **Professional Design**: Modern UI with CSS styling
- ✅ **Project Structure**: Well-organized file management

## 📚 Resources

- [Streamlit Documentation](https://docs.streamlit.io)
- [Scikit-learn ML Models](https://scikit-learn.org)
- [Kaggle House Prices Dataset](https://www.kaggle.com/c/house-prices-advanced-regression-techniques)

## 📧 Support

For issues or questions, refer to the application help tooltips (? icons) or the About section in the app.

---

**Created for**: SkillCraft Technology Internship  
**Task**: 01 — Linear Regression Prediction  
**Status**: ✅ Production Ready

