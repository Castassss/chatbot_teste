import sys
sys.path.append('src')
import duckdb
import pandas as pd

# Test direct database query
con = duckdb.connect('digital_twin.duckdb', read_only=True)

# Check if we have data for joao
result = con.execute("SELECT COUNT(*) as count FROM daily_health_summary WHERE user_name = 'joao'").fetchdf()
print(f'Total records for joao: {result.iloc[0]["count"]}')

# Test max sleep query
result = con.execute("SELECT sleep_duration_hours as max_sleep, day FROM daily_health_summary WHERE user_name = 'joao' AND sleep_duration_hours IS NOT NULL ORDER BY sleep_duration_hours DESC LIMIT 1").fetchdf()
if not result.empty:
    print(f'Max sleep: {result.iloc[0]["max_sleep"]}h on {result.iloc[0]["day"]}')
else:
    print('No sleep data found')

# Test max steps query
result = con.execute("SELECT steps as max_steps, day FROM daily_health_summary WHERE user_name = 'joao' AND steps IS NOT NULL ORDER BY steps DESC LIMIT 1").fetchdf()
if not result.empty:
    print(f'Max steps: {int(result.iloc[0]["max_steps"]):,} on {result.iloc[0]["day"]}')
else:
    print('No steps data found')

# Test our tool function
def test_health_query(question: str, user_name: str = "joao"):
    current_user = (user_name or "joao").lower()
    question_lower = question.lower()
    
    print(f"\n[DEBUG] Testing question: '{question}'")
    print(f"[DEBUG] Question lower: '{question_lower}'")
    
    response_parts = []
    
    # Check for maximum patterns
    max_words = ['máximo', 'máx', 'maior', 'melhor', 'recorde', 'mais', 'grande', 'alto']
    sleep_words = ['sono', 'dormi', 'horas', 'sleep']
    steps_words = ['passos', 'caminh', 'steps', 'andei', 'andar']
    
    has_max = any(word in question_lower for word in max_words)
    has_sleep = any(word in question_lower for word in sleep_words)
    has_steps = any(word in question_lower for word in steps_words)
    
    print(f"[DEBUG] Has max words: {has_max}")
    print(f"[DEBUG] Has sleep words: {has_sleep}")
    print(f"[DEBUG] Has steps words: {has_steps}")
    
    if has_max:
        if has_sleep:
            result = con.execute(f"SELECT sleep_duration_hours as max_value, day as max_date FROM daily_health_summary WHERE user_name = '{current_user}' AND sleep_duration_hours IS NOT NULL ORDER BY sleep_duration_hours DESC LIMIT 1").fetchdf()
            if not result.empty:
                response_parts.append(f"O máximo de horas que dormiste foi {result.iloc[0]['max_value']}h no dia {result.iloc[0]['max_date']}")
        
        elif has_steps:
            result = con.execute(f"SELECT steps as max_value, day as max_date FROM daily_health_summary WHERE user_name = '{current_user}' AND steps IS NOT NULL ORDER BY steps DESC LIMIT 1").fetchdf()
            if not result.empty:
                response_parts.append(f"O máximo de passos foi {int(result.iloc[0]['max_value']):,} no dia {result.iloc[0]['max_date']}")
    
    return "\n".join(response_parts) if response_parts else f"Não consegui interpretar: {question}"

# Test our function
print("\n" + "="*50)
print("TESTING OUR TOOL FUNCTION:")
print("="*50)

result1 = test_health_query("Qual o maior número de horas que dormiste?")
print(f"Result 1: {result1}")

result2 = test_health_query("Qual foi o dia com mais passos?")
print(f"Result 2: {result2}")

con.close()