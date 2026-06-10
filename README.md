# Launch Calculator - Streamlit Web App

Interactive 3D orbital mechanics visualization tool for analyzing launch trajectories and calculating delta-V requirements for orbital insertions.

## 🚀 Features

- **Interactive 3D Visualization**: Real-time Earth globe with target orbits
- **Launch Site Selection**: Enter custom coordinates or select from 6 predefined spaceports
- **Orbital Parameter Controls**: Adjust altitude and inclination with instant delta-V updates
- **Delta-V Calculations**: Comprehensive analysis including:
  - Earth rotation effects (maximized for eastward launches at equator)
  - Latitude constraints on minimum inclination
  - Gravity loss estimation
  - Inclination change penalties
- **Hohmann Transfer Analysis**: Calculate multi-burn transfer trajectories
- **Responsive Design**: Works on desktop, tablet, and mobile

## 📋 Prerequisites

- Python 3.8+
- pip or conda

## 🔧 Installation

### Option 1: Local Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/launch-calculator.git
cd streamlit_app
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/Scripts/activate  # On Windows
source venv/bin/activate      # On macOS/Linux
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Option 2: Docker

```bash
docker build -t launch-calculator .
docker run -p 8501:8501 launch-calculator
```

## 🎯 Running the App

### Local Streamlit

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

### Online Deployment

#### Streamlit Cloud (Free)

1. Push your repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Select `streamlit_app` folder
5. Specify `app.py` as the main file

#### Heroku

```bash
heroku create your-app-name
git push heroku main
```

#### AWS/GCP/Azure

Use standard container deployment with the included `Dockerfile`

## 📖 How to Use

### 1. Select Launch Site
- Choose from 6 predefined spaceports (KSC, SpaceX, Plesetsk, etc.)
- Or enter custom latitude/longitude coordinates
- Launch azimuth controls direction (90° = East for max efficiency)

### 2. Set Target Orbit
- **Altitude**: 100-40,000 km
- **Inclination**: 0-180°
- Real-time calculations update as you adjust

### 3. View Results
- **Total ΔV**: Delta-V required for orbital insertion
- **Breakdown**: Components (orbital velocity, penalties, benefits)
- **3D Visualization**: See your launch site and resulting orbit

### 4. Hohmann Transfers
- Calculate multi-burn transfers between orbits
- See individual burn requirements

## 🧮 Physics Model

### Delta-V Equation
```
ΔV_total = (V_orbital + ΔV_inclination - V_rotation_benefit) × (1 - G_losses)
```

Where:
- **V_orbital**: Velocity needed for circular orbit
- **ΔV_inclination**: Penalty for non-equatorial orbits
- **V_rotation_benefit**: Velocity from Earth's rotation (max at equator, eastward)
- **G_losses**: ~1.5-2% gravity losses during ascent

### Key Constants
- Earth radius: 6,371 km
- Earth rotation: 465.1 m/s (equator, eastward)
- Standard gravity parameter (μ): 3.986×10¹⁴ m³/s²

## 📊 Example Orbits

| Orbit | Altitude | Inclination | ΔV from KSC |
|-------|----------|-------------|------------|
| ISS | 400 km | 51.6° | ~9.3 km/s |
| GEO | 35,786 km | 0° | ~10.2 km/s |
| Polar | 400 km | 90° | ~10.5 km/s |

## 🔗 Project Structure

```
streamlit_app/
├── app.py                    # Main Streamlit application
├── orbital_mechanics.py      # Core orbital calculations
├── earth_model.py           # Geographic coordinate systems
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── .gitignore             # Git ignore rules
└── Dockerfile             # Container configuration (optional)
```

## 🐛 Troubleshooting

### "Module not found" error
```bash
pip install -r requirements.txt
```

### App running slowly
- Streamlit caches calculations automatically
- Clear cache: `streamlit cache clear`

### 3D visualization not loading
- Ensure plotly is installed: `pip install plotly`
- Try a different browser

## 🚀 Deployment Checklist

- [ ] All dependencies in `requirements.txt`
- [ ] Secrets/API keys in environment variables (if any)
- [ ] `.gitignore` configured
- [ ] README updated with deployment instructions
- [ ] Test locally: `streamlit run app.py`

## 📚 Further Development

Potential enhancements:
- [ ] Lambert solver for arbitrary transfers
- [ ] Real atmospheric model (COSPAR)
- [ ] Launch window planning
- [ ] Multi-stage rocket analysis
- [ ] Debris tracking integration
- [ ] Export trajectory data (CSV/JSON)
- [ ] Real-time weather integration
- [ ] Collision avoidance analysis

## 📝 License

MIT License - feel free to use and modify

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## 📧 Support

For issues and questions:
- Open a GitHub issue
- Email: your.email@example.com

## 🙏 Acknowledgments

- Orbital mechanics based on Vallado & Curtis
- UI powered by [Streamlit](https://streamlit.io)
- Visualization with [Plotly](https://plotly.com)

---

**Happy launching! 🚀**
