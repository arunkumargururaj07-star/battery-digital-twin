import streamlit.web.cli as stcli
import os, sys


# This finds the EXACT path to your current python.exe
def get_python_exe():
    return sys.executable


if __name__ == "__main__":
    # Point to your app.py file
    app_path = os.path.abspath(os.path.join(os.getcwd(), "app.py"))

    # We use sys.executable to bypass the Windows 'py' launcher error
    sys.argv = [
        "streamlit",
        "run",
        app_path,
        "--global.developmentMode=false",
    ]

    print(f"Starting Digital Twin using: {get_python_exe()}")
    sys.exit(stcli.main())