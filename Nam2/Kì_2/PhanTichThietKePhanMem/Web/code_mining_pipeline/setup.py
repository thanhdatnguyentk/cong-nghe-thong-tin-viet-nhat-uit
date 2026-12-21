from setuptools import setup, find_packages

setup(
    name="code-mining-pipeline",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "click",
        "GitPython",
        "requests",
        "tqdm",
        "python-dotenv",
        "flask",
    ],
    entry_points={
        "console_scripts": [
            "cmp=codemining_pipeline.cli:cli",
        ],
    },
)