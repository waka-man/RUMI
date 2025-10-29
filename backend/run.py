import os
import subprocess
from pathlib import Path
from app import create_app

def update_frontend_ip():
    """Auto-update frontend .env.local before starting backend"""
    try:
        frontend_dir = Path(__file__).parent.parent / 'frontend'
        script_path = frontend_dir / 'update-api-url.sh'
        
        if script_path.exists():
            print("🔍 Auto-detecting IP and updating frontend config...")
            result = subprocess.run(
                ['bash', str(script_path)],
                cwd=str(frontend_dir),
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                print(result.stdout.strip())
            else:
                print(f"⚠️  Could not update frontend IP: {result.stderr}")
        else:
            print("ℹ️  Frontend IP update script not found, skipping...")
    except Exception as e:
        print(f"⚠️  Error updating frontend IP: {e}")

app = create_app(os.getenv('FLASK_ENV', 'development'))

if __name__ == '__main__':
    # Auto-update frontend IP before starting
    update_frontend_ip()
    
    # Show detected config
    from app.config import get_local_ip, get_all_local_ips
    detected_ip = get_local_ip()
    all_ips = get_all_local_ips()
    
    print(f"\n🌐 Primary IP: {detected_ip}")
    print(f"📡 All detected IPs: {', '.join(all_ips)}")
    print(f"� CORS allowed origins ({len(app.config['CORS_ORIGINS'])} total):")
    for origin in app.config['CORS_ORIGINS'][:10]:  # Show first 10
        print(f"   • {origin}")
    if len(app.config['CORS_ORIGINS']) > 10:
        print(f"   ... and {len(app.config['CORS_ORIGINS']) - 10} more")
    print(f"🔗 Frontend URL: {app.config['FRONTEND_URL']}\n")
    
    app.run(
        host='0.0.0.0',
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
