IMAGE METADATA & GPS EXTRACTOR

A simple Python desktop application that allows users to view image metadata (EXIF), extract GPS coordinates, and generate PDF reports.

FEATURES

Load JPG, JPEG, and PNG images
Extract and display EXIF metadata
Extract GPS coordinates (if available)
Open image location in Google Maps
Generate PDF reports with metadata and image
Navigate through images in the same folder
View full metadata in a scrollable window

REQUIREMENTS

Python 3.x
Required Python packages:
pillow
fpdf
Install dependencies using:
pip install pillow fpdf

HOW TO RUN
Save the script as: main.py
Open terminal or command prompt
Navigate to the project folder
Run: python main.py

HOW TO USE

Click "Load Image" to select an image file.
The application will:
Display the image
Extract metadata
Show GPS coordinates (if available)
Available actions:
"Locate on Google Maps" → Opens location in browser
"View Full Metadata" → Displays all EXIF data
"Create Report" → Generates a PDF report
Use "Previous" and "Next" buttons to browse images in the same folder.

OUTPUT

PDF reports are saved in the same folder as the image.
File naming format:
image_name_report.pdf

NOTES

Not all images contain GPS metadata.
Metadata availability depends on the device used to capture the image.
Some EXIF fields are filtered out (binary or unsupported data).
