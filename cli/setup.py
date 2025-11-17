from setuptools import setup, find_packages

setup(
    name="ultimatum-n8n",
    version="1.0.0",
    description="Ultimate N8N Docker Configuration Manager",
    author="Yaroslav Dobrynin",
    packages=find_packages(),
    install_requires=[
        "rich>=13.7.0",
        "questionary>=2.0.1",
        "click>=8.1.7",
        "ruamel.yaml>=0.18.5",
        "python-dotenv>=1.0.0",
        "jinja2>=3.1.2",
        "pyyaml>=6.0.1",
    ],
    entry_points={
        "console_scripts": [
            "ultimatum-n8n=cli.main:main",
        ],
    },
    python_requires=">=3.8",
)

