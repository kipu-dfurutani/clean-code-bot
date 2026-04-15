from setuptools import setup, find_packages

setup(
    name="cleancode-bot",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "click>=8.1,<9",
        "openai>=1.30,<2",
        "python-dotenv>=1.0,<2",
    ],
    entry_points={
        "console_scripts": [
            "cleancode=src.cli:cli",
        ],
    },
    python_requires=">=3.10",
)
