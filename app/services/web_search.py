import wikipedia
import re
import signal
import threading
from functools import wraps
from app.services.cache import get_cached_answer, cache_answer

def detect_question_type(query: str) -> dict:
    """
    Detect the type of question to determine search strategy.
    Returns dict with question_type and search_hints.
    """
    query_lower = query.lower().strip()
    
    # Patterns for "who is" or "name of" questions (asking for a person)
    who_patterns = [
        r'who is (?:the )?(?:current )?(?:prime minister|president|chief minister|governor|minister|leader)',
        r'name of (?:the )?(?:current )?(?:prime minister|president|chief minister|governor|minister|leader)',
    ]
    
    # Patterns for "current" questions
    current_patterns = [
        r'current (?:prime minister|president|chief minister|governor|minister|leader)',
    ]
    
    # Check for "who is" or "name of" questions
    for pattern in who_patterns:
        if re.search(pattern, query_lower):
            position = extract_position(query_lower)
            
            # Extract entity (country/state) - look for "of [entity]"
            entity_match = re.search(r'(?:of|in)\s+([a-z\s]+?)(?:\?|$)', query_lower)
            entity = None
            if entity_match:
                entity = entity_match.group(1).strip()
                # Clean up common words
                entity = re.sub(r'\s+(the|a|an)\s+', ' ', entity).strip()
            
            return {
                'type': 'who_is_position',
                'entity': entity,
                'position': position
            }
    
    # Check for "current" questions
    for pattern in current_patterns:
        if re.search(pattern, query_lower):
            position = extract_position(query_lower)
            
            # Extract entity
            entity_match = re.search(r'(?:of|in)\s+([a-z\s]+?)(?:\?|$)', query_lower)
            entity = None
            if entity_match:
                entity = entity_match.group(1).strip()
                entity = re.sub(r'\s+(the|a|an)\s+', ' ', entity).strip()
            
            return {
                'type': 'current',
                'entity': entity,
                'position': position
            }
    
    return {'type': 'general', 'entity': None, 'position': None}

def extract_position(query: str) -> str:
    """Extract the position/role from the query."""
    positions = ['prime minister', 'president', 'chief minister', 'governor', 'minister', 'leader']
    for pos in positions:
        if pos in query.lower():
            return pos
    return None

def search_for_current_person(position: str, entity: str) -> str | None:
    """
    Search for the current person holding a position.
    Example: "prime minister of india" -> "Narendra Modi"
    """
    try:
        # Known current holders (can be expanded)
        known_current = {
            ("prime minister", "india"): "Narendra Modi",
            ("prime minister", "indian"): "Narendra Modi",
            ("president", "india"): "Droupadi Murmu",
            ("president", "united states"): "Joe Biden",
            ("president", "usa"): "Joe Biden",
            ("president", "us"): "Joe Biden",
        }
        
        # Check known current holders first
        entity_lower = entity.lower() if entity else ""
        key = (position.lower(), entity_lower)
        if key in known_current:
            return known_current[key]
        
        # Try different search strategies
        search_queries = []
        
        if entity:
            # Strategy 1: Search for "List of [position] of [entity]"
            search_queries.append(f"List of {position} of {entity}")
            # Strategy 2: Search for "[position] of [entity]"
            search_queries.append(f"{position} of {entity}")
        else:
            search_queries.append(f"List of {position}")
        
        for search_query in search_queries:
            try:
                # Search Wikipedia with timeout
                search_results = _wikipedia_search(search_query, results=5)
                
                # Try to find list page or current person page
                for result in search_results:
                    try:
                        # Get page summary (more sentences to find current info) with timeout
                        summary = _wikipedia_summary(result, sentences=5)
                        
                        # Look for current holder in the summary
                        # Pattern: "X is the current Y of Z" or "The current Y of Z is X"
                        current_patterns = [
                            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})\s+is\s+the\s+current\s+' + re.escape(position),
                            r'The\s+current\s+' + re.escape(position) + r'\s+[^.]+\s+is\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})',
                            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})\s+has\s+been\s+the\s+current',
                            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})\s+is\s+the\s+incumbent',
                            r'Incumbent[^:]*:\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})',
                        ]
                        
                        for pattern in current_patterns:
                            match = re.search(pattern, summary, re.IGNORECASE)
                            if match:
                                name = match.group(1).strip()
                                # Filter out common false positives
                                if name not in ['The', 'A', 'An', 'This', 'That', 'Since'] and 2 <= len(name.split()) <= 3:
                                    return name
                        
                        # If it's a list page, try to get the first entry (usually current)
                        if 'list' in result.lower():
                            # Get full page content for list pages
                            try:
                                page = wikipedia.page(result)
                                content = page.content[:2000]  # First 2000 chars
                                
                                # Look for "Incumbent" or "Current" sections
                                incumbent_match = re.search(r'Incumbent[^:]*:\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})', content, re.IGNORECASE)
                                if incumbent_match:
                                    name = incumbent_match.group(1).strip()
                                    if 2 <= len(name.split()) <= 3:
                                        cache_answer(cache_query, name)  # Cache the result
                                        return name
                                
                                # Look for table format or first entry
                                lines = content.split('\n')[:20]
                                for line in lines:
                                    # Look for name patterns at start of line
                                    name_match = re.search(r'^\|\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})', line)
                                    if name_match:
                                        name = name_match.group(1).strip()
                                        return name
                            except:
                                pass
                    except:
                        continue
            except:
                continue
        
        # Special handling for India Prime Minister (most common query)
        if position == "prime minister" and entity and "india" in entity.lower():
            try:
                # Direct search for Narendra Modi with timeout
                summary = _wikipedia_summary("Narendra Modi", sentences=1)
                if "prime minister" in summary.lower() and "india" in summary.lower():
                    name = "Narendra Modi"
                    return name
            except:
                pass
        
        return None
    except Exception as e:
        print(f"Error searching for current person: {e}")
        return None

def extract_direct_answer(text: str, max_length: int = 200) -> str:
    """
    Extract a direct, factual answer from Wikipedia text.
    Focuses on the first sentence and key facts, removing descriptive fluff.
    """
    if not text:
        return ""
    
    # Remove citations like [1], [2], etc.
    text = re.sub(r'\[\d+\]', '', text)
    text = re.sub(r'\[citation needed\]', '', text)
    text = re.sub(r'\(listen\)', '', text, flags=re.IGNORECASE)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if not sentences:
        return text[:max_length]
    
    # Get the first sentence (usually the most direct answer)
    first_sentence = sentences[0]
    
    # Clean up common Wikipedia patterns that make answers descriptive
    # Remove phrases like "is a", "is an", "was a", etc. if they make it too long
    # But keep essential information
    
    # If first sentence is too long, try to extract key facts
    if len(first_sentence) > max_length:
        # Try to find a shorter, more direct part
        # Look for patterns like "X is Y" or "X refers to Y"
        patterns = [
            # Pattern: "X is Y" or "X are Y"
            r'([A-Z][^.!?]{0,80}(?:is|are|was|were|refers to|means|denotes|represents|stands for)[^.!?]{0,100})',
            # Pattern: "X, Y" (definition format)
            r'([A-Z][^,]{0,100},[^.!?]{0,80})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                extracted = match.group(1).strip()
                # Remove trailing commas and clean up
                extracted = re.sub(r',\s*$', '', extracted)
                if 20 <= len(extracted) <= max_length:
                    return extracted
        
        # If no pattern found, try to get the core definition
        # Look for the subject and predicate
        words = first_sentence.split()
        if len(words) > 15:  # If sentence is too long
            # Try to find where the actual definition starts
            # Usually after "is", "are", "was", "were", "refers to", etc.
            key_words = ['is', 'are', 'was', 'were', 'refers', 'means', 'denotes']
            for i, word in enumerate(words):
                if word.lower() in key_words and i < len(words) - 1:
                    # Take from the key word to the end, but limit length
                    core = ' '.join(words[i:i+20])
                    if len(core) <= max_length:
                        return core
                    break
        
        # Last resort: truncate first sentence intelligently at word boundary
        words = first_sentence.split()
        result = []
        for word in words:
            if len(' '.join(result + [word])) <= max_length - 3:
                result.append(word)
            else:
                break
        return ' '.join(result) + '...'
    
    return first_sentence

def _run_with_timeout(func, timeout_seconds, *args, **kwargs):
    """Run a function with timeout using threading (works on all platforms)."""
    result = [None]
    exception = [None]
    
    def target():
        try:
            result[0] = func(*args, **kwargs)
        except Exception as e:
            exception[0] = e
    
    thread = threading.Thread(target=target)
    thread.daemon = True
    thread.start()
    thread.join(timeout=timeout_seconds)
    
    if thread.is_alive():
        # Thread is still running, timeout occurred
        raise TimeoutError(f"Operation timed out after {timeout_seconds} seconds")
    
    if exception[0]:
        raise exception[0]
    
    return result[0]

def _wikipedia_summary(query, sentences=1):
    """Wrapper for wikipedia.summary with timeout."""
    try:
        return _run_with_timeout(
            lambda: wikipedia.summary(query, sentences=sentences, auto_suggest=True, redirect=True),
            timeout_seconds=5
        )
    except TimeoutError:
        raise
    except Exception as e:
        raise

def _wikipedia_search(query, results=3):
    """Wrapper for wikipedia.search with timeout."""
    try:
        return _run_with_timeout(
            lambda: wikipedia.search(query, results=results),
            timeout_seconds=3
        )
    except TimeoutError:
        raise
    except Exception as e:
        raise

def search_web(query: str) -> str | None:
    """
    Search Wikipedia and return a direct, factual answer.
    Returns concise answers instead of descriptive paragraphs.
    Handles "who is" questions to get actual names instead of definitions.
    Uses caching to improve performance.
    """
    # Check cache first
    cached_answer = get_cached_answer(query)
    if cached_answer:
        return cached_answer
    
    try:
        wikipedia.set_lang("en")
        
        # Detect question type
        question_info = detect_question_type(query)
        
        # Handle "who is [position] of [entity]" questions
        if question_info['type'] in ['who_is_position', 'current']:
            position = question_info.get('position')
            entity = question_info.get('entity')
            
            if position:
                # Search for the current person
                current_person = search_for_current_person(position, entity or "")
                if current_person:
                    # Format the answer nicely
                    if entity:
                        answer = f"{current_person} is the current {position} of {entity.title()}."
                    else:
                        answer = f"{current_person} is the current {position}."
                    cache_answer(query, answer)  # Cache the result
                    return answer
        
        # For general questions, proceed with normal search
        # First, try to search for the exact page
        try:
            # Get page summary (1 sentence for direct answer) with timeout
            summary = _wikipedia_summary(query, sentences=1)
            
            # Check if this is a definition page when we want a person
            # If query asks "who is" but we get a definition, try alternative search
            if question_info['type'] == 'who_is_position' and any(word in summary.lower() for word in ['is a', 'is an', 'refers to', 'is the']):
                # This might be a definition, try to find the actual person
                if question_info.get('position') and question_info.get('entity'):
                    current_person = search_for_current_person(question_info['position'], question_info['entity'])
                    if current_person:
                        return f"{current_person} is the current {question_info['position']} of {question_info['entity'].title()}."
            
            # Extract and clean the answer
            direct_answer = extract_direct_answer(summary, max_length=200)
            
            # If we got a good answer, return it
            if direct_answer and len(direct_answer) > 10:
                return direct_answer.strip()
            
            # If first sentence wasn't good, try 2-3 sentences and extract key info
            summary = _wikipedia_summary(query, sentences=3)
            direct_answer = extract_direct_answer(summary, max_length=200)
            
            result = direct_answer.strip() if direct_answer else None
            if result:
                cache_answer(query, result)  # Cache the result
            return result
            
        except wikipedia.DisambiguationError as e:
            # If multiple pages exist, try the first option
            try:
                summary = _wikipedia_summary(e.options[0], sentences=1)
                direct_answer = extract_direct_answer(summary, max_length=200)
                result = direct_answer.strip() if direct_answer else None
                if result:
                    cache_answer(query, result)
                return result
            except:
                # If first option fails, try searching
                return search_wikipedia_alternative(query)
                
        except wikipedia.PageError:
            # Page doesn't exist, try searching
            return search_wikipedia_alternative(query)
            
        except TimeoutError:
            print(f"Wikipedia search timed out for: {query}")
            return None
            
    except Exception as e:
        print(f"Wikipedia search error: {e}")
        return search_wikipedia_alternative(query)

def search_wikipedia_alternative(query: str) -> str | None:
    """
    Alternative search method: search Wikipedia and get the best match.
    Uses timeout and caching.
    """
    try:
        # Search for pages with timeout
        search_results = _wikipedia_search(query, results=3)
        
        if not search_results:
            return None
        
        # Try the first result
        for result in search_results:
            try:
                summary = _wikipedia_summary(result, sentences=1)
                direct_answer = extract_direct_answer(summary, max_length=200)
                if direct_answer and len(direct_answer) > 10:
                    answer = direct_answer.strip()
                    cache_answer(query, answer)  # Cache the result
                    return answer
            except:
                continue
        
        return None
    except TimeoutError:
        print(f"Wikipedia alternative search timed out for: {query}")
        return None
    except:
        return None
