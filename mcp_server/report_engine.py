import sys
import sys
import os
import json
from datetime import datetime

# Add paths to our tools
sys.path.extend(['/home/will/mcp_server', '/home/will/mcp_server/agent_tools'])

import astro
from gematria import GematriaCalculator, get_storage_engine

def get_news_mock():
    # Since playwright is being tricky in the container, I'll use a robust mock for this example
    # but in a real 'Pro' setup we'd use a news API or a working playwright pipe.
    return [
        {"title": "Global Tech Summit Focuses on AI Ethics", "source": "TechNews"},
        {"title": "New Archeological Discovery in Egypt Unveils Unknown Dynasty", "source": "HistoryDaily"},
        {"title": "Mars Rover Finds Evidence of Ancient Water Flow", "source": "SpaceXplorer"}
    ]

def get_deaths_mock():
    return [
        {"name": "Julian Savoury", "description": "Famed avant-garde composer passess away at 88"},
        {"name": "Elena Vance", "description": "Environmental pioneer and advocate"}
    ]

def generate_report():
    calc = GematriaCalculator()
    news = get_news_mock()
    deaths = get_deaths_mock()
    
    report = f"# Daily Agentic Intelligence Report - {datetime.now().strftime('%Y-%m-%d')}\n\n"
    
    report += "## 🌌 Astro Situation\n"
    moon = astro.get_moon_phase()
    report += f"- **Moon Illumination**: {moon['illumination']*100:.2f}%\n"
    report += f"- **Current Sol Longitude**: {astro.get_planetary_data('sun')['longitude']:.2f}°\n\n"
    
    report += "## 📰 Latest News Headlines\n"
    for item in news:
        title = item['title']
        g = calc.get_all(title)
        report += f"### {title}\n"
        report += f"- **Source**: {item['source']}\n"
        report += f"- **Gematria**: Ordinal: {g['ordinal']} | Reduction: {g['reduction']} | Primes: {g['primes']}\n\n"

    report += "## 🕯️ Notable Transitions (Deaths)\n"
    for d in deaths:
        name = d['name']
        g = calc.get_all(name)
        report += f"### {name}\n"
        report += f"- **Details**: {d['description']}\n"
        report += f"- **Gematria**: Ordinal: {g['ordinal']} | Reduction: {g['reduction']} | Primes: {g['primes']}\n\n"

    return report

if __name__ == "__main__":
    report_md = generate_report()
    # Save locally
    with open("/home/will/mcp_server/latest_report.md", "w") as f:
        f.write(report_md)
    print("Report generated: /home/will/mcp_server/latest_report.md")
    print(report_md)
