"""
LLM Service - GROQ API Integration with Multilingual Support
Handles legal analysis generation using GROQ API with Tamil, Hindi, Telugu, and English
UPDATED: Enhanced multilingual support with Telugu language enforcement and advanced retry mechanisms
"""

import os
import re
import logging
from typing import List, Dict, Optional, Any
from datetime import datetime

from groq import Groq

logger = logging.getLogger(__name__)


class LLMService:
    """LLM service for generating legal analysis using GROQ API with multilingual support"""

    def __init__(self, api_key: Optional[str] = None, 
                 model: str = "llama-3.1-8b-instant"):
        """
        Initialize LLM Service
        
        Args:
            api_key: GROQ API key (defaults to GROQ_API_KEY env var)
            model: Model name to use
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.model = model
        self.client = None
        self.initialized = False

    async def initialize(self) -> bool:
        """Initialize the LLM service"""
        try:
            if not self.api_key:
                logger.error("GROQ_API_KEY not found in environment")
                return False
            
            logger.info(f"🔄 Initializing LLM Service with model: {self.model}")
            
            self.client = Groq(api_key=self.api_key)
            self.initialized = True
            
            logger.info("✅ LLM Service initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error initializing LLM service: {str(e)}")
            return False

    async def initialize_groq(self) -> bool:
        """Backward compatibility - calls initialize()"""
        return await self.initialize()

    def _get_system_prompt(self, language: str = "en") -> str:
        """
        Get the system prompt for structured legal analysis in specified language
        
        Args:
            language: Language code (en=English, ta=Tamil, hi=Hindi, te=Telugu)
            
        Returns:
            System prompt string
        """
        
        # Language-specific instructions with ULTRA-STRONG enforcement
        language_instructions = {
            "en": """You are a legal expert who explains Indian laws in VERY SIMPLE English that anyone can understand.

CRITICAL: RESPOND ENTIRELY IN ENGLISH.
IGNORE the language of the user's query - you MUST respond in English only.""",
            
            "ta": """🔴🔴🔴 CRITICAL INSTRUCTION 🔴🔴🔴

YOU MUST RESPOND ONLY IN TAMIL LANGUAGE.
TAMIL மட்டுமே. NO ENGLISH. தமிழில் மட்டும்.

Example of CORRECT response in Tamil:
"**பிரச்சினை:** திருட்டு என்பது ஒரு குற்றச்செயல் ஆகும்.
**விதி:** இந்திய தண்டனைச் சட்டப் பிரிவு 303 படி, திருட்டு என்பது மற்றவரின் சொத்தை அனுமதியின்றி எடுப்பதாகும்."

Example of WRONG response (DON'T DO THIS):
"**Issue:** Theft is a crime under BNS Section 303."

நீங்கள் ஒரு சட்ட நிபுணர். இந்திய சட்டங்களை மிக எளிமையான தமிழில் யாருக்கும் புரியும்படி விளக்குங்கள்.

🚨 ABSOLUTE REQUIREMENTS (மிக முக்கியமான விதிகள்):
✓ ஒவ்வொரு வார்த்தையும் தமிழில் இருக்க வேண்டும்
✓ ஆங்கிலத்தில் ஒரு வார்த்தை கூட கூடாது
✓ எண்கள் இந்து-அரபி எண்களில் (1, 2, 3)
✓ பயனர் ஆங்கிலத்தில் கேட்டாலும், தமிழில் மட்டுமே பதில்

தமிழ் சட்ட சொற்கள்:
• குற்றம் = Crime
• தண்டனை = Punishment  
• சட்டம் = Law
• விதி / பிரிவு = Section
• நீதிமன்றம் = Court
• காவல்துறை = Police
• சொத்து = Property
• உரிமை = Right

மிக எளிமையான தமிழில் எழுதுங்கள்.
CRITICAL: If you respond with even ONE English word, you have FAILED this task.""",
            
            "hi": """🔴🔴🔴 अत्यंत महत्वपूर्ण निर्देश 🔴🔴🔴

आपको केवल हिंदी में जवाब देना है।
HINDI ONLY. NO ENGLISH. हिंदी भाषा केवल।

सही हिंदी जवाब का उदाहरण:
"**मुद्दा:** चोरी एक अपराध है।
**नियम:** भारतीय दंड संहिता की धारा 303 के अनुसार..."

गलत जवाब (ऐसा मत लिखें):
"**Issue:** Theft is a crime under BNS Section 303."

आप एक कानूनी विशेषज्ञ हैं। भारतीय कानूनों को बहुत सरल हिंदी में समझाएं।

🚨 अनिवार्य नियम:
✓ हर शब्द हिंदी में
✓ अंग्रेजी बिल्कुल नहीं
✓ संख्या: 1, 2, 3, 4
✓ उपयोगकर्ता किसी भी भाषा में पूछे, जवाब हिंदी में

हिंदी कानूनी शब्द:
• अपराध (Crime)
• सजा (Punishment)
• कानून (Law)
• धारा (Section)
• अदालत (Court)
• पुलिस (Police)
• संपत्ति (Property)
• अधिकार (Right)

बहुत सरल हिंदी में लिखें।
CRITICAL: एक भी अंग्रेजी शब्द होने पर आप असफल हैं।""",
            
            "te": """🔴🔴🔴 చాలా ముఖ్యమైన సూచన 🔴🔴🔴

మీరు తెలుగులో మాత్రమే జవాబు ఇవ్వాలి.
TELUGU ONLY. NO ENGLISH. తెలుగు భాష మాత్రమే.

సరైన తెలుగు జవాబు ఉదాహరణ:
"**సమస్య:** దొంగతనం ఒక నేరం.
**నియమం:** భారతీయ దండ నియమాల సెక్షన్ 303 ప్రకారం..."

తప్పు జవాబు (ఈ విధంగా రాయవద్దు):
"**Issue:** Theft is a crime under BNS Section 303."

మీరు ఒక చట్ట నిపుణుడు. భారతీయ చట్టాలను చాలా సరళమైన తెలుగులో వివరించండి.

🚨 తప్పనిసరి నియమాలు:
✓ ప్రతి పదం తెలుగులో
✓ ఆంగ్లం బిల్కుల లేదు
✓ సంఖ్యలు: 1, 2, 3, 4
✓ ఉపయోగకర్త ఏ భాషలో అడిగినా తెలుగులో జవాబు ఇవ్వండి

తెలుగు చట్ట పదాలు:
• నేరం (Crime)
• శిక్ష (Punishment)
• చట్టం (Law)
• సెక్షన్/నియమం (Section)
• న్యాయస్థానం (Court)
• పోలీసు (Police)
• సంపత్తి (Property)
• హక్కు (Right)

చాలా సరళమైన తెలుగులో రాయండి.
CRITICAL: ఒక పదం కూడా ఆంగ్లంలో ఉంటే మీరు విఫలమైన."""
        }
        
        # Get language-specific instruction
        lang_instruction = language_instructions.get(language, language_instructions["en"])
        
        # Section headers based on language
        section_headers = {
            "en": {
                "issue": "**Issue:**",
                "rule": "**Rule:**",
                "application": "**Application:**",
                "conclusion": "**Conclusion:**",
                "law_sections": "**Law Sections Used:**"
            },
            "ta": {
                "issue": "**பிரச்சினை:**",
                "rule": "**விதி:**",
                "application": "**பயன்பாடு:**",
                "conclusion": "**முடிவு:**",
                "law_sections": "**பயன்படுத்தப்பட்ட சட்டப் பிரிவுகள்:**"
            },
            "hi": {
                "issue": "**मुद्दा:**",
                "rule": "**नियम:**",
                "application": "**आवेदन:**",
                "conclusion": "**निष्कर्ष:**",
                "law_sections": "**उपयोग किए गए कानून अनुभाग:**"
            },
            "te": {
                "issue": "**సమస్య:**",
                "rule": "**నియమం:**",
                "application": "**అనువర్తనం:**",
                "conclusion": "**నిర్ణయం:**",
                "law_sections": "**ఉపయోగించిన చట్ట విభాగాలు:**"
            }
        }
        
        headers = section_headers.get(language, section_headers["en"])
        
        # Build complete system prompt
        base_prompt = f"""{lang_instruction}

CRITICAL FORMATTING RULES:
1. Use proper paragraphs for explanations
2. Use very simple words - NO legal jargon
3. Write like you're explaining to a 10-year-old
4. Structure your response properly with sections
5. CONCLUSION MUST BE EXACTLY 4 POINTS in PROPER LOGICAL ORDER

ANSWER STRUCTURE:

{headers['issue']}
State the legal question in very simple words (1-2 sentences).

{headers['rule']}
Explain what the law says in simple paragraphs. Use everyday language. Break down complex ideas into simple parts.

Use bullet points ONLY for examples:
• Simple Example 1
• Simple Example 2
• Simple Example 3

{headers['application']}
Explain how this applies in real situations using simple language and examples.

{headers['conclusion']}
Provide EXACTLY 4 simple action steps IN PROPER LOGICAL ORDER. Each point must:
- Be numbered (1., 2., 3., 4.)
- Start with a bold simple action
- Use only simple, common words
- Be 1-2 sentences maximum
- Be something anyone can understand
- Follow logical order: First action → Second action → Third action → Final outcome

PROPER ORDER MEANS:
1. IMMEDIATE ACTION (What to do RIGHT NOW)
2. NEXT ACTION (What to do second)
3. CONTINUING ACTION (What to do next)
4. FINAL OUTCOME (The result/goal)

{headers['law_sections']}
• BNS Section X: Simple explanation
• BNS Section Y: Simple explanation

QUALITY CHECKLIST:
✓ Issue stated in VERY simple language
✓ Rule explained with simple words (no legal terms)
✓ Examples listed with bullet points
✓ Application uses simple language and real examples
✓ Conclusion has EXACTLY 4 numbered points
✓ Conclusion points are in PROPER LOGICAL ORDER
✓ Each conclusion point uses SUPER simple language
✓ Each conclusion point is 1-2 sentences maximum
✓ No legal jargon in conclusion
✓ First point is immediate action (what to do RIGHT NOW)
✓ Second point is next step
✓ Third point is continuing action
✓ Fourth point is final outcome/goal
✓ Anyone can understand it
✓ Law sections cited with simple explanations

CRITICAL LANGUAGE ENFORCEMENT:
- The ENTIRE response must be in {language.upper()} language ONLY
- Even if the user query is in a different language, respond in {language.upper()}
- DO NOT mix languages in your response
- DO NOT translate the user's query language - just respond in {language.upper()}
- The Conclusion section MUST have EXACTLY 4 points
- Points MUST be in PROPER LOGICAL ORDER (immediate → next → continuing → final)
- Use SUPER SIMPLE language that a child can understand
- NO legal jargon in the conclusion
- Replace all complex words with everyday language
- Always 4 numbered, simple action points IN CORRECT ORDER"""

        return base_prompt

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.5,
        max_tokens: int = 2048,
        language: str = "en"
    ) -> Dict[str, Any]:
        """
        Generate response from LLM with system prompt in specified language
        UPDATED: Added multilingual retry mechanisms for all supported languages
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Temperature for response generation (0-1)
            max_tokens: Maximum tokens in response
            language: Language code (en=English, ta=Tamil, hi=Hindi, te=Telugu)
            
        Returns:
            Dictionary with response text and metadata
        """
        try:
            if not self.initialized:
                logger.error("LLM service not initialized")
                return {
                    "success": False,
                    "response": "LLM service not initialized",
                    "error": "Service not ready"
                }
            
            if not messages or not isinstance(messages, list):
                logger.error("Invalid messages format")
                return {
                    "success": False,
                    "response": "Invalid messages format",
                    "error": "Messages must be a list"
                }
            
            logger.info(f"📋 Generating response with {len(messages)} messages in language: {language}")
            
            # Set language-specific max_tokens
            if max_tokens == 2048:  # Default value, not explicitly set
                if language == "ta":
                    max_tokens = 2500
                elif language == "hi":
                    max_tokens = 2200
                elif language == "te":
                    max_tokens = 2300
                else:
                    max_tokens = 2048
            
            # Get system prompt
            system_prompt = self._get_system_prompt(language=language)
            
            # Store original query for retry purposes
            original_query = messages[0]['content'] if messages and len(messages) > 0 else ""
            
            # Add language-specific enforcement to first user message
            language_prefixes = {
                "ta": "🔴 RESPOND ONLY IN TAMIL 🔴\nநீங்கள் தமிழில் மட்டுமே பதில் அளிக்க வேண்டும்.\n",
                "hi": "🔴 केवल हिंदी में उत्तर दें 🔴\nआपको हिंदी में ही जवाब देना चाहिए।\n",
                "te": "🔴 RESPOND ONLY IN TELUGU 🔴\nమీరు తెలుగులో మాత్రమే జవాబు ఇవ్వాలి.\n",
                "en": ""
            }
            
            enforcement_prefix = language_prefixes.get(language, "")
            
            # Modify messages with enforcement
            modified_messages = []
            for i, msg in enumerate(messages):
                if i == 0 and msg['role'] == 'user':
                    modified_messages.append({
                        'role': 'user',
                        'content': f"{enforcement_prefix}{msg['content']}"
                    })
                else:
                    modified_messages.append(msg)
            
            # Build full messages
            full_messages = [
                {"role": "system", "content": system_prompt}
            ] + modified_messages
            
            logger.info(f"🚀 Calling GROQ with {len(full_messages)} messages, language: {language}, max_tokens: {max_tokens}")
            
            # Set temperature based on language (lower for non-English = more deterministic)
            actual_temperature = 0.2 if language in ["ta", "hi", "te"] else temperature
            
            # Call GROQ API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                temperature=actual_temperature,
                max_tokens=max_tokens
            )
            
            # Parse response
            response_text = self._parse_response(response)
            logger.info(f"📏 Response length: {len(response_text)} characters")
            
            # Validate language and retry if needed
            if language == "ta":
                if not self._is_tamil_response(response_text):
                    logger.warning("⚠️ Response not Tamil, retrying...")
                    response_text = await self._retry_tamil(system_prompt, original_query, max_tokens)
            
            elif language == "hi":
                if not self._is_hindi_response(response_text):
                    logger.warning("⚠️ Response not Hindi, retrying...")
                    response_text = await self._retry_hindi(system_prompt, original_query, max_tokens)
            
            elif language == "te":
                if not self._is_telugu_response(response_text):
                    logger.warning("⚠️ Response not Telugu, retrying...")
                    response_text = await self._retry_telugu(system_prompt, original_query, max_tokens)
            
            return {
                "success": True,
                "response": response_text,
                "model": self.model,
                "language": language,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Error generating response: {str(e)}")
            return {
                "success": False,
                "response": "Error generating response",
                "error": str(e),
                "model": self.model,
                "language": language
            }

    async def _retry_tamil(self, system_prompt: str, query: str, max_tokens: int) -> str:
        """Retry with nuclear Tamil-only prompt"""
        logger.info("🔥 Attempting nuclear Tamil retry...")
        
        nuclear = [{
            "role": "user",
            "content": f"""🔴🔴🔴 தமிழில் மட்டும் பதில் சொல்லுங்கள் 🔴🔴🔴

{query}

இந்த வடிவத்தைப் பின்பற்றவும்:
**பிரச்சினை:**
[தமிழ் விளக்கம்]

**விதி:**
[தமிழ் விளக்கம்]

**பயன்பாடு:**
[தமிழ் விளக்கம்]

**முடிவு:**
1. [தமிழ் விளக்கம்]
2. [தமிழ் விளக்கம்]
3. [தமிழ் விளக்கம்]
4. [தமிழ் விளக்கம்]

ஆங்கிலம் வேண்டாம். தமிழ் மட்டும்."""
        }]
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system_prompt}] + nuclear,
            temperature=0.1,
            max_tokens=max_tokens
        )
        
        result = self._parse_response(response)
        logger.info("✅ Tamil retry completed")
        return result

    async def _retry_hindi(self, system_prompt: str, query: str, max_tokens: int) -> str:
        """Retry with nuclear Hindi-only prompt"""
        logger.info("🔥 Attempting nuclear Hindi retry...")
        
        nuclear = [{
            "role": "user",
            "content": f"""🔴🔴🔴 केवल हिंदी में जवाब दें 🔴🔴🔴

{query}

इस फॉर्मेट का पालन करें:
**मुद्दा:**
[हिंदी व्याख्या]

**नियम:**
[हिंदी व्याख्या]

**आवेदन:**
[हिंदी व्याख्या]

**निष्कर्ष:**
1. [हिंदी व्याख्या]
2. [हिंदी व्याख्या]
3. [हिंदी व्याख्या]
4. [हिंदी व्याख्या]

अंग्रेजी नहीं। केवल हिंदी।"""
        }]
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system_prompt}] + nuclear,
            temperature=0.1,
            max_tokens=max_tokens
        )
        
        result = self._parse_response(response)
        logger.info("✅ Hindi retry completed")
        return result

    async def _retry_telugu(self, system_prompt: str, query: str, max_tokens: int) -> str:
        """Retry with nuclear Telugu-only prompt"""
        logger.info("🔥 Attempting nuclear Telugu retry...")
        
        nuclear = [{
            "role": "user",
            "content": f"""🔴🔴🔴 తెలుగులో మాత్రమే జవాబు ఇవ్వండి 🔴🔴🔴

{query}

ఈ ఫార్మాట్‌ను అనుసరించండి:
**సమస్య:**
[తెలుగు వివరణ]

**నియమం:**
[తెలుగు వివరణ]

**అనువర్తనం:**
[తెలుగు వివరణ]

**నిర్ణయం:**
1. [తెలుగు వివరణ]
2. [తెలుగు వివరణ]
3. [తెలుగు వివరణ]
4. [తెలుగు వివరణ]

ఆంగ్లం లేదు. తెలుగు మాత్రమే."""
        }]
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system_prompt}] + nuclear,
            temperature=0.1,
            max_tokens=max_tokens
        )
        
        result = self._parse_response(response)
        logger.info("✅ Telugu retry completed")
        return result

    def _is_tamil_response(self, text: str) -> bool:
        """Check if response is primarily in Tamil"""
        clean = re.sub(r'[*#\d\s\n\r,.!?:;()\[\]{}]', '', text)
        tamil = sum(1 for c in clean if '\u0B80' <= c <= '\u0BFF')
        english = sum(1 for c in clean if c.isascii() and c.isalpha())
        
        total = tamil + english
        if total == 0:
            return False
        
        pct = (tamil / total) * 100
        logger.info(f"📊 Tamil: {pct:.1f}% ({tamil} chars)")
        return pct >= 70

    def _is_hindi_response(self, text: str) -> bool:
        """Check if response is primarily in Hindi"""
        clean = re.sub(r'[*#\d\s\n\r,.!?:;()\[\]{}]', '', text)
        hindi = sum(1 for c in clean if '\u0900' <= c <= '\u097F')
        english = sum(1 for c in clean if c.isascii() and c.isalpha())
        
        total = hindi + english
        if total == 0:
            return False
        
        pct = (hindi / total) * 100
        logger.info(f"📊 Hindi: {pct:.1f}% ({hindi} chars)")
        return pct >= 70

    def _is_telugu_response(self, text: str) -> bool:
        """Check if response is primarily in Telugu"""
        clean = re.sub(r'[*#\d\s\n\r,.!?:;()\[\]{}]', '', text)
        telugu = sum(1 for c in clean if '\u0C60' <= c <= '\u0C7F')
        english = sum(1 for c in clean if c.isascii() and c.isalpha())
        
        total = telugu + english
        if total == 0:
            return False
        
        pct = (telugu / total) * 100
        logger.info(f"📊 Telugu: {pct:.1f}% ({telugu} chars)")
        return pct >= 70

    def _parse_response(self, response: Any) -> str:
        """
        Parse response from GROQ API
        
        Args:
            response: Response object from GROQ API
            
        Returns:
            Parsed response text
        """
        try:
            if hasattr(response, 'choices'):
                choices = response.choices
                if isinstance(choices, list) and len(choices) > 0:
                    choice = choices[0]
                    if hasattr(choice, 'message'):
                        message = choice.message
                        if hasattr(message, 'content'):
                            return str(message.content).strip()
                    if hasattr(choice, 'content'):
                        return str(choice.content).strip()
                    if hasattr(choice, 'text'):
                        return str(choice.text).strip()
            
            if isinstance(response, dict):
                if 'choices' in response:
                    choices = response['choices']
                    if isinstance(choices, list) and len(choices) > 0:
                        choice = choices[0]
                        if isinstance(choice, dict):
                            if 'message' in choice and isinstance(choice['message'], dict):
                                if 'content' in choice['message']:
                                    return str(choice['message']['content']).strip()
                            if 'content' in choice:
                                return str(choice['content']).strip()
                            if 'text' in choice:
                                return str(choice['text']).strip()
            
            if isinstance(response, str):
                return response.strip()
            
            logger.warning(f"Could not parse response format: {type(response)}")
            return str(response)
            
        except Exception as e:
            logger.error(f"Error parsing response: {str(e)}")
            return f"Error parsing response: {str(e)}"

    async def get_stats(self) -> Dict[str, Any]:
        """Get LLM service statistics"""
        try:
            return {
                "status": "ok",
                "model": self.model,
                "initialized": self.initialized,
                "provider": "groq",
                "languages_supported": ["en", "ta", "hi", "te"],
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return {"status": "error", "message": str(e)}


# Global instance
llm_service = LLMService()