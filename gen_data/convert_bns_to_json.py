import re
import json
import PyPDF2
from typing import List, Dict, Optional

class BNSPDFtoJSON:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.sections = []
        self.current_chapter = ""
        self.current_chapter_name = ""
        
    def extract_text_from_pdf(self) -> str:
        """Extract all text from PDF"""
        text = ""
        with open(self.pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text
    
    def identify_chapter(self, text: str) -> tuple:
        """Identify chapter number and name from text"""
        chapter_pattern = r'CHAPTER\s+([IVXLCDM]+)\s*\n\s*([A-Z\s,]+)'
        match = re.search(chapter_pattern, text)
        if match:
            return match.group(1), match.group(2).strip()
        return self.current_chapter, self.current_chapter_name
    
    def categorize_section(self, chapter_name: str) -> str:
        """Categorize based on chapter name"""
        category_map = {
            "PRELIMINARY": "preliminary",
            "PUNISHMENTS": "punishments",
            "GENERAL EXCEPTIONS": "exceptions",
            "ABETMENT": "abetment",
            "OFFENCES AGAINST WOMAN AND CHILD": "women_and_children",
            "OFFENCES AFFECTING THE HUMAN BODY": "human_body",
            "OFFENCES AGAINST THE STATE": "state",
            "OFFENCES RELATING TO THE ARMY": "military",
            "OFFENCES RELATING TO ELECTIONS": "elections",
            "OFFENCES AGAINST THE PUBLIC TRANQUILLITY": "public_order",
            "OFFENCES BY OR RELATING TO PUBLIC SERVANTS": "public_servants",
            "FALSE EVIDENCE": "evidence",
            "OFFENCES AFFECTING THE PUBLIC HEALTH": "public_health",
            "OFFENCES RELATING TO RELIGION": "religion",
            "OFFENCES AGAINST PROPERTY": "property",
            "OFFENCES RELATING TO DOCUMENTS": "documents",
            "CRIMINAL INTIMIDATION": "intimidation"
        }
        
        for key, value in category_map.items():
            if key in chapter_name.upper():
                return value
        return "general"
    
    def extract_penalties(self, content: str) -> str:
        """Extract penalty information from section content"""
        penalty_keywords = [
            "shall be punished",
            "imprisonment",
            "fine",
            "death",
            "life",
            "community service"
        ]
        
        penalties = []
        lines = content.split('.')
        
        for line in lines:
            if any(keyword in line.lower() for keyword in penalty_keywords):
                # Clean and extract penalty
                penalty = re.sub(r'\s+', ' ', line.strip())
                if len(penalty) > 0 and len(penalty) < 500:
                    penalties.append(penalty)
        
        return '; '.join(penalties[:3]) if penalties else "Not specified"
    
    def extract_keywords(self, title: str, content: str) -> List[str]:
        """Extract relevant keywords from section"""
        # Common legal terms to filter out
        stop_words = {'the', 'and', 'or', 'of', 'to', 'a', 'in', 'is', 'for', 'with',
                     'shall', 'be', 'any', 'person', 'which', 'such', 'that', 'by'}
        
        # Combine title and first 200 chars of content
        text = (title + ' ' + content[:200]).lower()
        
        # Extract words
        words = re.findall(r'\b[a-z]{4,}\b', text)
        
        # Filter and count
        word_freq = {}
        for word in words:
            if word not in stop_words:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top 5 keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, _ in sorted_words[:5]]
    
    def parse_sections(self, text: str) -> List[Dict]:
        """Parse all sections from the PDF text"""
        sections = []
        
        # Pattern to match section headers (e.g., "303. Theft.—")
        section_pattern = r'(\d+)\.\s+([^.—]+)[.—]'
        
        # Split text into chunks by section numbers
        matches = list(re.finditer(section_pattern, text))
        
        for i, match in enumerate(matches):
            section_num = match.group(1)
            section_title = match.group(2).strip()
            
            # Extract content between this section and next
            start_pos = match.end()
            end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            content = text[start_pos:end_pos].strip()
            
            # Skip if content is too short (likely not a real section)
            if len(content) < 50:
                continue
            
            # Update chapter context
            chapter_info = self.identify_chapter(text[max(0, start_pos-2000):start_pos])
            if chapter_info[0]:
                self.current_chapter = chapter_info[0]
                self.current_chapter_name = chapter_info[1]
            
            # Extract subsections
            subsection_pattern = rf'{section_num}\((\d+)\)'
            subsections = re.findall(subsection_pattern, content)
            subsection_ids = [f"{section_num}({sub})" for sub in subsections]
            
            # Build section object
            section_obj = {
                "id": f"BNS_{section_num}",
                "section": section_num,
                "title": section_title,
                "content": content[:2000],  # Limit content length
                "category": self.categorize_section(self.current_chapter_name),
                "chapter": self.current_chapter,
                "chapter_name": self.current_chapter_name,
                "subsections": subsection_ids,
                "penalties": self.extract_penalties(content),
                "keywords": self.extract_keywords(section_title, content),
                "related_sections": []  # Can be populated later with similarity analysis
            }
            
            sections.append(section_obj)
        
        return sections
    
    def convert_to_json(self, output_path: str = "bns_sections.json"):
        """Main method to convert PDF to JSON"""
        print("Extracting text from PDF...")
        text = self.extract_text_from_pdf()
        
        print("Parsing sections...")
        self.sections = self.parse_sections(text)
        
        print(f"Found {len(self.sections)} sections")
        
        # Save to JSON
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.sections, f, indent=2, ensure_ascii=False)
        
        print(f"Successfully saved to {output_path}")
        
        return self.sections

# Usage
if __name__ == "__main__":
    # Convert BNS PDF
    converter = BNSPDFtoJSON(r"c:\Users\dsund\Downloads\sattamadhi\law data\legislative bns.pdf")
    sections = converter.convert_to_json("bns_sections2.json")
    
    # Print sample
    print("\nSample section:")
    print(json.dumps(sections[0], indent=2))
    