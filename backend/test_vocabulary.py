import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.vocabulary_analysis import vocab_service

print("=" * 60)
print("📝 VOCABULARY ANALYSIS TEST")
print("=" * 60)

# Test different answers
test_cases = [
    {
        "name": "Poor Answer (many fillers)",
        "text": "Um, well, like, a list is, you know, basically just like a thing that, uh, holds stuff. It's, um, kind of like an array, I mean, yeah.",
        "role": "Python Developer"
    },
    {
        "name": "Good Answer",
        "text": "A list in Python is a mutable sequence data structure that can contain elements of different types. Lists support various operations including indexing, slicing, and methods like append and remove. Unlike tuples, lists can be modified after creation.",
        "role": "Python Developer"
    },
    {
        "name": "Excellent Answer",
        "text": "Lists are dynamic arrays in Python that provide mutable sequence functionality. They implement the sequence protocol and support heterogeneous element storage. Key characteristics include O(1) append operations, dynamic resizing, and comprehensive built-in methods for manipulation. The implementation utilizes contiguous memory allocation with over-allocation strategies for efficient amortized performance.",
        "role": "Python Developer"
    }
]

for i, test in enumerate(test_cases, 1):
    print(f"\n{'='*60}")
    print(f"Test {i}: {test['name']}")
    print(f"{'='*60}")
    print(f"\n📝 Answer: {test['text']}\n")
    
    result = vocab_service.analyze_text(test['text'], test['role'])
    
    print(f"📊 VOCABULARY ANALYSIS:")
    print(f"   Overall Score:     {result['overall_score']:.1f}/100")
    print(f"   Grammar Score:     {result['grammar_score']:.1f}/100")
    print(f"   Complexity:        {result['complexity_score']:.1f}/100")
    print(f"   Technical Terms:   {result['technical_score']:.1f}/100")
    print(f"   Word Count:        {result['word_count']}")
    print(f"   Unique Words:      {result['unique_words']}")
    print(f"   Diversity:         {result['vocabulary_diversity']:.2f}")
    print(f"   Filler Words:      {result['filler_words_count']}")
    
    if result['filler_words_list']:
        print(f"   Fillers Found:     {', '.join(result['filler_words_list'])}")
    
    print(f"   Avg Sentence Len:  {result['avg_sentence_length']:.1f} words")
    print(f"   Readability:       {result['readability']:.1f}")

print("\n" + "=" * 60)