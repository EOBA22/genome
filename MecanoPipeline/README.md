# MecanoPipeline

## Overview
MecanoPipeline is a Python-based data processing pipeline designed to streamline and automate various tasks related to data analysis and manipulation. This project provides a modular structure that allows for easy extension and maintenance.

## Installation
To set up the MecanoPipeline project, follow these steps:

1. Clone the repository:
   ```
   git clone https://github.com/r1cebank/genome.git
   cd MecanoPipeline
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   ```

3. Activate the virtual environment:
   - On Windows:
     ```
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```
     source venv/bin/activate
     ```

4. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage
After setting up the environment, you can run the pipeline using the following command:
```
python src/mecano_pipeline/pipeline.py
```

## Testing
To run the unit tests for the pipeline, execute:
```
pytest src/tests/test_pipeline.py
```

## Contributing
Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for details.