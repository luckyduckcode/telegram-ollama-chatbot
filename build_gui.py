"""
Build script to create executable from Telegram Ollama Chatbot GUI
Using auto-py-to-exe for easy packaging
"""

import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Install required packages for building"""
    packages = [
        'auto-py-to-exe',
        'pyinstaller'
    ]
    
    print("Installing build requirements...")
    for package in packages:
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"✅ Installed {package}")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")
            return False
    
    return True

def create_build_spec():
    """Create PyInstaller spec file for custom build"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

import os
from pathlib import Path

block_cipher = None

# Get the directory where the script is located
script_dir = os.path.dirname(os.path.abspath('gui/telegram_ollama_chatbot_gui.py'))

a = Analysis(
    ['gui/telegram_ollama_chatbot_gui.py'],
    pathex=[script_dir],
    binaries=[],
    datas=[
        ('security/*.json', 'security'),
        ('automation/*.py', 'automation'),
        ('rag_databases/*.py', 'rag_databases'),
        ('*.bat', '.'),
        ('*.md', '.'),
        ('important_readme/*.md', 'important_readme'),
    ],
    hiddenimports=[
        'tkinter',
        'tkinter.ttk',
        'tkinter.scrolledtext',
        'tkinter.messagebox',
        'tkinter.filedialog',
        'requests',
        'subprocess',
        'threading',
        'json',
        'datetime',
        'pathlib',
        'pathlib.Path',
        'dotenv',
        'psutil',
        'flask',
        'concurrent.futures',
        'concurrent.futures.ThreadPoolExecutor',
        'logging',
        'traceback',
        'time',
        'os',
        'sys',
        'platform',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Telegram_Ollama_Chatbot_Controller',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/bot_icon.ico' if os.path.exists('assets/bot_icon.ico') else None,
    version_file='version_info.txt' if os.path.exists('version_info.txt') else None,
)
'''
    
    with open('telegram_ollama_chatbot_gui.spec', 'w') as f:
        f.write(spec_content)
    
    print("✅ Created build specification file")

def create_version_info():
    """Create version info file for Windows executable"""
    version_content = '''# UTF-8
#
# Version information for Telegram Ollama Chatbot Controller
#

VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1,0,0,0),
    prodvers=(1,0,0,0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
    ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'Telegram Ollama Chatbot'),
        StringStruct(u'FileDescription', u'Telegram Ollama Chatbot Desktop Controller'),
        StringStruct(u'FileVersion', u'1.0.0.0'),
        StringStruct(u'InternalName', u'Telegram_Ollama_Chatbot_Controller'),
        StringStruct(u'LegalCopyright', u'© 2025 Telegram Ollama Chatbot'),
        StringStruct(u'OriginalFilename', u'Telegram_Ollama_Chatbot_Controller.exe'),
        StringStruct(u'ProductName', u'Telegram Ollama Chatbot Controller'),
        StringStruct(u'ProductVersion', u'1.0.0.0')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
'''
    
    with open('version_info.txt', 'w') as f:
        f.write(version_content)
    
    print("✅ Created version info file")

def create_icon():
    """Create a simple icon file"""
    # This would create a basic ICO file
    # For now, we'll just create the directory
    os.makedirs('assets', exist_ok=True)
    print("💡 Icon directory created. Add bot_icon.ico to assets/ for custom icon")

def build_executable():
    """Build the executable using PyInstaller"""
    print("Building executable...")
    
    try:
        # Build using the spec file
        result = subprocess.run([
            sys.executable, '-m', 'PyInstaller',
            '--clean',
            '--noconfirm',
            'telegram_ollama_chatbot_gui.spec'
        ], check=True, capture_output=True, text=True)
        
        print("✅ Build completed successfully!")
        print("\n📁 Executable created in: dist/Telegram_Ollama_Chatbot_Controller.exe")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        print("Error output:", e.stderr)
        return False

def build_with_auto_py_to_exe():
    """Alternative: Build using auto-py-to-exe GUI"""
    print("\n🎨 Starting auto-py-to-exe GUI...")
    print("Manual configuration needed:")
    print("1. Select Script Location: gui/telegram_ollama_chatbot_gui.py")
    print("2. Select 'One File' option")
    print("3. Select 'Window Based' (Console Window = No)")
    print("4. Add Icon: assets/bot_icon.ico (if available)")
    print("5. Additional Files: Include security/, automation/, logs/ folders")
    print("6. Click 'Convert .py to .exe'")
    
    try:
        subprocess.run([sys.executable, '-m', 'auto_py_to_exe'])
    except Exception as e:
        print(f"Failed to start auto-py-to-exe: {e}")
        print("Try running: pip install auto-py-to-exe")

def main():
    """Main build process"""
    print("🤖 Telegram Ollama Chatbot GUI Build Script")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not Path('gui/telegram_ollama_chatbot_gui.py').exists():
        print("❌ Please run this script from the telegram bot root directory")
        return
    
    # Install requirements
    if not install_requirements():
        print("❌ Failed to install requirements")
        return
    
    print("\n📦 Preparing build files...")
    create_version_info()
    create_icon()
    create_build_spec()
    
    print("\n🔧 Building desktop app automatically...")
    
    # choice = input("\nEnter choice (1 or 2): ").strip()
    choice = '1'  # Auto-select option 1
    
    if choice == '1':
        success = build_executable()
        if success:
            print("\n🎉 Build completed!")
            print("📁 Find your executable in: dist/Telegram_Ollama_Chatbot_Controller.exe")
            print("\n📋 To distribute:")
            print("1. Copy the entire 'telegram bot' folder")
            print("2. Include Telegram_Ollama_Chatbot_Controller.exe")
            print("3. Ensure Python environment is available or included")
        else:
            print("\n❌ Build failed. Try method 2 for manual configuration.")
    
    elif choice == '2':
        build_with_auto_py_to_exe()
    
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()