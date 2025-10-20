from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import Tool
import duckdb
import pandas as pd
import re
from datetime import date, timedelta
import os
from typing import Any


def parse_days_input(value: Any, default: int = 30) -> int:
    """Parse different possible 'days' inputs and return an integer.

    Accepts:
    - int
    - string like '30'
    - string like 'days=30' or 'days:30'
    - None -> returns default
    """
    if value is None:
        return default

    # If already int-like
    try:
        return int(value)
    except Exception:
        pass

    # If string, try to extract digits
    if isinstance(value, str):
        # Strip whitespace
        s = value.strip()
        # common patterns: 'days=30', 'days:30', 'days 30'
        m = re.search(r"(\d+)", s)
        if m:
            try:
                return int(m.group(1))
            except Exception:
                return default

    return default



# --------------------------------------------------------
# Universal Health Query Tool
# --------------------------------------------------------

def create_universal_health_query_tool(user_name: str = None) -> Tool:
    """Cria tool universal que responde a QUALQUER pergunta específica sobre dados de saúde."""
    
    def _universal_health_query(question: str) -> str:
        """Converte pergunta em linguagem natural para query SQL e retorna resposta específica."""
        try:
            # Determine the database path
            if os.name == 'nt':  # Windows
                project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
                db_path = os.path.join(project_root, "digital_twin.duckdb")
            else:  # Linux/Docker/Railway
                db_path = "/app/digital_twin.duckdb"  # Railway path
            
            print(f"[DEBUG] Trying to connect to: {db_path}")
            print(f"[DEBUG] File exists: {os.path.exists(db_path)}")
            
            if not os.path.exists(db_path):
                return f"Base de dados não encontrada em: {db_path}"
            
            con = duckdb.connect(db_path, read_only=True)
            current_user = (user_name or "joao").lower()
            question_lower = question.lower()
            
            # Parse dates from questions
            date_patterns = [
                r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})',  # DD/MM/YYYY or DD-MM-YYYY
                r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})',  # YYYY/MM/DD or YYYY-MM-DD
                r'(\d{1,2}) de (\w+)',                 # "15 de setembro"
                r'ontem',                              # yesterday
                r'hoje',                               # today
                r'anteontem'                           # day before yesterday
            ]
            
            target_date = None
            if 'ontem' in question_lower:
                target_date = (date.today() - timedelta(days=1)).strftime('%Y-%m-%d')
            elif 'hoje' in question_lower:
                target_date = date.today().strftime('%Y-%m-%d')
            elif 'anteontem' in question_lower:
                target_date = (date.today() - timedelta(days=2)).strftime('%Y-%m-%d')
            else:
                # Try to extract specific dates
                for pattern in date_patterns[:2]:  # DD/MM/YYYY and YYYY/MM/DD
                    match = re.search(pattern, question)
                    if match:
                        if len(match.group(1)) == 4:  # YYYY format
                            year, month, day = match.groups()
                        else:  # DD format
                            day, month, year = match.groups()
                        try:
                            target_date = f"{year}-{month.zfill(2)}-{day.zfill(2)}"
                            break
                        except:
                            continue
            
            response_parts = []
            
            # SPECIFIC DATE QUERIES
            if target_date:
                # Query for specific date
                date_query = f"""
                    SELECT 
                        day,
                        resting_hr,
                        steps,
                        spo2,
                        bedtime,
                        wake_time,
                        sleep_duration_hours
                    FROM daily_health_summary
                    WHERE user_name = '{current_user}' 
                    AND day = date '{target_date}'
                """
                
                date_df = con.execute(date_query).fetchdf()
                
                if not date_df.empty:
                    row = date_df.iloc[0]
                    response_parts.append(f"No dia {target_date}:")
                    
                    if pd.notna(row['resting_hr']):
                        response_parts.append(f"• Batimento cardíaco em repouso: {row['resting_hr']} bpm")
                    if pd.notna(row['steps']):
                        response_parts.append(f"• Passos: {int(row['steps']):,}")
                    if pd.notna(row['spo2']):
                        response_parts.append(f"• Saturação de oxigénio: {row['spo2']}%")
                    if pd.notna(row['sleep_duration_hours']):
                        response_parts.append(f"• Horas de sono: {row['sleep_duration_hours']}h")
                    if pd.notna(row['bedtime']) and pd.notna(row['wake_time']):
                        response_parts.append(f"• Horário: dormiste às {row['bedtime']}, acordaste às {row['wake_time']}")
                
                # Check workouts for that date
                workout_query = f"""
                    SELECT type, duration_minutes, distance_km, name
                    FROM workouts
                    WHERE user_name = '{current_user}' 
                    AND date = date '{target_date}'
                """
                workout_df = con.execute(workout_query).fetchdf()
                
                if not workout_df.empty:
                    response_parts.append("• Treinos:")
                    for _, workout in workout_df.iterrows():
                        workout_info = f"  - {workout['type']}: {workout['duration_minutes']} min"
                        if pd.notna(workout['distance_km']) and workout['distance_km'] > 0:
                            workout_info += f", {workout['distance_km']} km"
                        if pd.notna(workout['name']):
                            workout_info += f" ({workout['name']})"
                        response_parts.append(workout_info)
                
                if date_df.empty and workout_df.empty:
                    response_parts.append(f"Não há dados registados para {target_date}")
            
            # MAXIMUM/MINIMUM QUERIES - ALWAYS check these patterns first
            if any(word in question_lower for word in ['máximo', 'máx', 'maior', 'melhor', 'recorde', 'mais', 'grande', 'alto']):
                if any(word in question_lower for word in ['sono', 'dormi', 'horas', 'sleep']):
                    max_query = f"""
                        SELECT 
                            sleep_duration_hours as max_value,
                            day as max_date
                        FROM daily_health_summary
                        WHERE user_name = '{current_user}' 
                        AND sleep_duration_hours IS NOT NULL
                        ORDER BY sleep_duration_hours DESC
                        LIMIT 1
                    """
                    result = con.execute(max_query).fetchdf()
                    if not result.empty:
                        response_parts.append(f"O máximo de horas que dormiste foi {result.iloc[0]['max_value']}h no dia {result.iloc[0]['max_date']}")
                
                elif any(word in question_lower for word in ['passos', 'caminh', 'steps', 'andei', 'andar']):
                    max_query = f"""
                        SELECT 
                            steps as max_value,
                            day as max_date
                        FROM daily_health_summary
                        WHERE user_name = '{current_user}' 
                        AND steps IS NOT NULL
                        ORDER BY steps DESC
                        LIMIT 1
                    """
                    result = con.execute(max_query).fetchdf()
                    if not result.empty:
                        response_parts.append(f"O máximo de passos foi {int(result.iloc[0]['max_value']):,} no dia {result.iloc[0]['max_date']}")
                
                elif any(word in question_lower for word in ['batimento', 'cardíaco', 'coração', 'bpm', 'heart']):
                    max_query = f"""
                        SELECT 
                            resting_hr as max_value,
                            day as max_date
                        FROM daily_health_summary
                        WHERE user_name = '{current_user}' 
                        AND resting_hr IS NOT NULL
                        ORDER BY resting_hr DESC
                        LIMIT 1
                    """
                    result = con.execute(max_query).fetchdf()
                    if not result.empty:
                        response_parts.append(f"O batimento cardíaco mais alto em repouso foi {result.iloc[0]['max_value']} bpm no dia {result.iloc[0]['max_date']}")
                
                elif any(word in question_lower for word in ['treino', 'exercício', 'workout', 'atividade']):
                    max_query = f"""
                        SELECT 
                            duration_minutes as max_value,
                            date as max_date,
                            type,
                            name
                        FROM workouts
                        WHERE user_name = '{current_user}'
                        ORDER BY duration_minutes DESC
                        LIMIT 1
                    """
                    result = con.execute(max_query).fetchdf()
                    if not result.empty:
                        row = result.iloc[0]
                        workout_name = f" ({row['name']})" if pd.notna(row['name']) else ""
                        response_parts.append(f"O treino mais longo foi {row['max_value']} minutos de {row['type']}{workout_name} no dia {row['max_date']}")
                
                # If no specific metric found, show all maximums
                if not response_parts:
                    all_max_query = f"""
                        SELECT 
                            'Sono' as metric,
                            MAX(sleep_duration_hours) as max_value,
                            (SELECT day FROM daily_health_summary d2 WHERE d2.user_name = '{current_user}' AND d2.sleep_duration_hours = MAX(d1.sleep_duration_hours) LIMIT 1) as max_date,
                            'horas' as unit
                        FROM daily_health_summary d1 WHERE user_name = '{current_user}' AND sleep_duration_hours IS NOT NULL
                        UNION ALL
                        SELECT 
                            'Passos' as metric,
                            MAX(steps) as max_value,
                            (SELECT day FROM daily_health_summary d2 WHERE d2.user_name = '{current_user}' AND d2.steps = MAX(d1.steps) LIMIT 1) as max_date,
                            'passos' as unit
                        FROM daily_health_summary d1 WHERE user_name = '{current_user}' AND steps IS NOT NULL
                        UNION ALL
                        SELECT 
                            'Batimento Cardíaco' as metric,
                            MAX(resting_hr) as max_value,
                            (SELECT day FROM daily_health_summary d2 WHERE d2.user_name = '{current_user}' AND d2.resting_hr = MAX(d1.resting_hr) LIMIT 1) as max_date,
                            'bpm' as unit
                        FROM daily_health_summary d1 WHERE user_name = '{current_user}' AND resting_hr IS NOT NULL
                    """
                    result = con.execute(all_max_query).fetchdf()
                    if not result.empty:
                        response_parts.append("Teus recordes pessoais:")
                        for _, row in result.iterrows():
                            if row['metric'] == 'Passos':
                                response_parts.append(f"• {row['metric']}: {int(row['max_value']):,} {row['unit']} ({row['max_date']})")
                            else:
                                response_parts.append(f"• {row['metric']}: {row['max_value']} {row['unit']} ({row['max_date']})")
            
            # MINIMUM QUERIES  
            elif any(word in question_lower for word in ['mínimo', 'mín', 'menor', 'pior', 'baixo']):
                if any(word in question_lower for word in ['sono', 'dormi', 'horas']):
                    min_query = f"""
                        SELECT 
                            MIN(sleep_duration_hours) as min_value,
                            day as min_date
                        FROM daily_health_summary
                        WHERE user_name = '{current_user}' 
                        AND sleep_duration_hours IS NOT NULL
                        ORDER BY sleep_duration_hours ASC
                        LIMIT 1
                    """
                    result = con.execute(min_query).fetchdf()
                    if not result.empty:
                        response_parts.append(f"O mínimo de horas que dormiste foi {result.iloc[0]['min_value']}h no dia {result.iloc[0]['min_date']}")
                
                elif any(word in question_lower for word in ['passos', 'caminh']):
                    min_query = f"""
                        SELECT 
                            MIN(steps) as min_value,
                            day as min_date
                        FROM daily_health_summary
                        WHERE user_name = '{current_user}' 
                        AND steps IS NOT NULL
                        ORDER BY steps ASC
                        LIMIT 1
                    """
                    result = con.execute(min_query).fetchdf()
                    if not result.empty:
                        response_parts.append(f"O mínimo de passos foi {int(result.iloc[0]['min_value']):,} no dia {result.iloc[0]['min_date']}")
            
            # WEEKLY/MONTHLY PATTERNS
            elif any(word in question_lower for word in ['semana', 'mês', 'tendência']):
                if any(word in question_lower for word in ['sono', 'dormi']):
                    weekly_query = f"""
                        SELECT 
                            EXTRACT(DOW FROM day) as day_of_week,
                            ROUND(AVG(sleep_duration_hours), 1) as avg_sleep
                        FROM daily_health_summary
                        WHERE user_name = '{current_user}' 
                        AND sleep_duration_hours IS NOT NULL
                        AND day >= date '{date.today() - timedelta(days=30)}'
                        GROUP BY EXTRACT(DOW FROM day)
                        ORDER BY day_of_week
                    """
                    result = con.execute(weekly_query).fetchdf()
                    if not result.empty:
                        days = ['Domingo', 'Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado']
                        response_parts.append("Padrão de sono por dia da semana:")
                        for _, row in result.iterrows():
                            day_name = days[int(row['day_of_week'])]
                            response_parts.append(f"• {day_name}: {row['avg_sleep']}h em média")
            
            # RECENT TRENDS (last 7 days)
            elif any(word in question_lower for word in ['últimos', 'recente', 'esta semana']):
                recent_query = f"""
                    SELECT 
                        day,
                        resting_hr,
                        steps,
                        sleep_duration_hours
                    FROM daily_health_summary
                    WHERE user_name = '{current_user}' 
                    AND day >= date '{date.today() - timedelta(days=7)}'
                    ORDER BY day DESC
                """
                result = con.execute(recent_query).fetchdf()
                if not result.empty:
                    response_parts.append("Últimos 7 dias:")
                    for _, row in result.iterrows():
                        day_info = f"• {row['day']}: "
                        details = []
                        if pd.notna(row['steps']):
                            details.append(f"{int(row['steps']):,} passos")
                        if pd.notna(row['sleep_duration_hours']):
                            details.append(f"{row['sleep_duration_hours']}h sono")
                        if pd.notna(row['resting_hr']):
                            details.append(f"{row['resting_hr']} bpm")
                        
                        day_info += ", ".join(details) if details else "sem dados"
                        response_parts.append(day_info)
            
            con.close()
            
            # FALLBACK: If no response yet but question contains steps/passos keywords
            if not response_parts and any(word in question_lower for word in ['passos', 'steps', 'caminh', 'andei', 'andar']):
                # Re-connect and get recent steps data
                con = duckdb.connect(db_path, read_only=True)
                steps_query = f"""
                    SELECT 
                        day,
                        steps
                    FROM daily_health_summary
                    WHERE user_name = '{current_user}' 
                    AND steps IS NOT NULL
                    ORDER BY day DESC
                    LIMIT 7
                """
                result = con.execute(steps_query).fetchdf()
                con.close()
                
                if not result.empty:
                    if 'ontem' in question_lower or 'último' in question_lower:
                        # Get yesterday or last day data
                        latest_row = result.iloc[0]
                        response_parts.append(f"Ontem ({latest_row['day']}) dei {int(latest_row['steps']):,} passos")
                    else:
                        # Show recent days
                        response_parts.append("Passos nos últimos dias:")
                        for _, row in result.iterrows():
                            response_parts.append(f"• {row['day']}: {int(row['steps']):,} passos")
            
            if not response_parts:
                return f"Não consegui interpretar a pergunta '{question}'. Podes perguntar sobre dias específicos, máximos/mínimos, ou tendências dos teus dados de saúde."
            
            return "\n".join(response_parts)
            
        except Exception as e:
            return f"Erro ao processar a pergunta ({str(e)}). Tenta reformular ou ser mais específico."

    tool = Tool(
        name="universal_health_query",
        description=(
            "TOOL PRINCIPAL para TODOS os dados de saúde pessoais. Use SEMPRE para: "
            "passos (ontem, hoje, últimos dias), sono, batimentos cardíacos, SpO2, "
            "máximos, mínimos, recordes, dados específicos de datas, tendências. "
            "Exemplos: 'passos ontem', 'sono nos últimos 5 dias', 'máximo de passos', "
            "'dados do dia X'. NUNCA responda sem usar esta tool para dados pessoais."
        ),
        func=_universal_health_query,
    )

    return tool


# --------------------------------------------------------
# Web Search Tool
# --------------------------------------------------------

def create_web_search_tool() -> Tool:
    """Cria a tool de web search usando DuckDuckGo."""
    search = DuckDuckGoSearchRun()
    
    tool = Tool(
        name="web_search",
        description=(
            "Procura informação atualizada sobre empresas, mercado de trabalho ou tópicos que não estão no teu perfil. "
            "Usa quando precisares de informação sobre empresas específicas ou contexto externo."
        ),
        func=search.run,
    )
    return tool


# --------------------------------------------------------
# Health / Lifestyle Tool
# --------------------------------------------------------

def create_health_tool(user_name: str = None) -> Tool:
    """Cria a tool que fornece informações de saúde e estilo de vida com base nos dados do Apple Health para um utilizador específico."""
    
    def _get_health_summary(days: int = 30) -> str:
        """Extrai dados de saúde do banco DuckDB e devolve um resumo natural para o utilizador atual."""
        try:
            # Normalize days input (accept '30', 'days=30', 'days:30', etc.)
            days = parse_days_input(days)
            # Determine the database path (same logic as init script)
            if os.name == 'nt':  # Windows
                # Go to project root: src/app/utils/tools.py -> ../../.. -> project root
                project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
                db_path = os.path.join(project_root, "digital_twin.duckdb")
            else:  # Linux/Docker
                db_path = "/data/digital_twin.duckdb"
            
            con = duckdb.connect(db_path, read_only=True)
            
            # Use the provided user_name or default to a fallback
            current_user = (user_name or "joao").lower()  # Convert to lowercase for database consistency
            
            query = f"""
                SELECT 
                    COUNT(*) as total_days,
                    ROUND(AVG(resting_hr), 1) as avg_hr,
                    ROUND(MIN(resting_hr), 1) as min_hr,
                    ROUND(MAX(resting_hr), 1) as max_hr,
                    ROUND(AVG(steps), 0) as avg_steps,
                    ROUND(MIN(steps), 0) as min_steps,
                    ROUND(MAX(steps), 0) as max_steps,
                    ROUND(AVG(spo2), 1) as avg_spo2,
                    ROUND(MIN(spo2), 1) as min_spo2,
                    ROUND(MAX(spo2), 1) as max_spo2,
                    ROUND(AVG(sleep_duration_hours), 1) as avg_sleep,
                    ROUND(MIN(sleep_duration_hours), 1) as min_sleep,
                    ROUND(MAX(sleep_duration_hours), 1) as max_sleep
                FROM daily_health_summary
                WHERE user_name = '{current_user}' 
                AND day >= date '{date.today() - timedelta(days=days)}'
                AND resting_hr IS NOT NULL
            """
            df = con.execute(query).fetchdf()
            con.close()

            if df.empty or df.iloc[0]['total_days'] == 0:
                return f"Não há dados de saúde disponíveis para {current_user} nos últimos {days} dias."
            
            row = df.iloc[0]
            total_days = int(row.get("total_days", 0))
            
            # Heart rate data
            avg_hr = row.get("avg_hr", 0)
            min_hr = row.get("min_hr", 0)
            max_hr = row.get("max_hr", 0)
            
            # Steps data
            avg_steps = int(row.get("avg_steps", 0))
            min_steps = int(row.get("min_steps", 0))
            max_steps = int(row.get("max_steps", 0))
            
            # SpO2 data
            avg_spo2 = row.get("avg_spo2", 0)
            min_spo2 = row.get("min_spo2", 0)
            max_spo2 = row.get("max_spo2", 0)
            
            # Sleep data
            avg_sleep = row.get("avg_sleep", 0)
            min_sleep = row.get("min_sleep", 0)
            max_sleep = row.get("max_sleep", 0)

            # Build comprehensive summary
            summary = f"Nos últimos {days} dias tiveste {total_days} dias de dados registados"
            
            # Heart rate summary
            summary += f". O teu ritmo cardíaco em repouso teve uma média de {avg_hr} bpm"
            if min_hr and max_hr:
                summary += f", variando entre {min_hr} e {max_hr} bpm"
            
            # Steps summary
            summary += f". Caminhaste em média {avg_steps:,} passos por dia"
            if min_steps and max_steps:
                summary += f", com um mínimo de {min_steps:,} e máximo de {max_steps:,} passos"
            
            # Evaluate step goals
            if avg_steps >= 10000:
                summary += ". Excelente! Estás a superar o objetivo recomendado de 10.000 passos diários"
            elif avg_steps >= 7500:
                summary += ". Bom trabalho! Estás perto do objetivo de 10.000 passos diários"
            elif avg_steps >= 5000:
                summary += ". Não está mal, mas poderias tentar aumentar um pouco a atividade diária"
            else:
                summary += ". Considera aumentar a tua atividade física diária para melhorar a saúde"
            
            # SpO2 summary
            if avg_spo2:
                summary += f". A tua saturação de oxigénio média foi de {avg_spo2}%"
                if avg_spo2 >= 98:
                    summary += " (excelente)"
                elif avg_spo2 >= 95:
                    summary += " (normal)"
                else:
                    summary += " (pode precisar de atenção médica)"
            
            # Sleep summary
            if avg_sleep:
                summary += f". Dormiste em média {avg_sleep} horas por noite"
                if avg_sleep >= 8.0:
                    summary += " (excelente duração de sono)"
                elif avg_sleep >= 7.0:
                    summary += " (boa duração de sono)"
                elif avg_sleep >= 6.0:
                    summary += " (um pouco abaixo do recomendado)"
                else:
                    summary += " (duração insuficiente - considera dormir mais cedo)"
            
            summary += "."

            return summary.strip()

        except Exception as e:
            return f"Não foi possível aceder aos dados de saúde ({str(e)})."

    tool = Tool(
        name="health_summary",
        description=(
            "Fornece informações abrangentes sobre saúde e estilo de vida (passos, batimentos cardíacos, SpO2, sono) "
            "com base nos dados do Apple Health exportados para o DuckDB. "
            "Usa esta ferramenta quando forem feitas perguntas sobre hábitos de saúde, bem-estar, rotina, energia, "
            "passos diários, qualidade do sono, ou qualquer métrica de saúde geral."
        ),
        func=_get_health_summary,
    )

    return tool


# --------------------------------------------------------
# Workout Tool
# --------------------------------------------------------

def create_workout_tool(user_name: str = None) -> Tool:
    """Cria a tool que fornece informações sobre treinos e atividades físicas para um utilizador específico."""
    
    def _get_workout_summary(days: int = 30) -> str:
        """Extrai dados de treinos do banco DuckDB e devolve um resumo natural para o utilizador atual."""
        try:
            # Normalize days input (accept '30', 'days=30', 'days:30', etc.)
            days = parse_days_input(days)
            # Determine the database path (same logic as init script)
            if os.name == 'nt':  # Windows
                # Go to project root: src/app/utils/tools.py -> ../../.. -> project root
                project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
                db_path = os.path.join(project_root, "digital_twin.duckdb")
            else:  # Linux/Docker
                db_path = "/data/digital_twin.duckdb"
            
            con = duckdb.connect(db_path, read_only=True)
            
            # Use the provided user_name or default to a fallback
            current_user = (user_name or "joao").lower()  # Convert to lowercase for database consistency
            
            # Get workout summary for the specified period
            query = f"""
                SELECT 
                    COUNT(*) as total_workouts,
                    ROUND(SUM(duration_minutes), 1) as total_minutes,
                    ROUND(SUM(distance_km), 2) as total_distance,
                    type,
                    COUNT(*) as type_count
                FROM workouts
                WHERE user_name = '{current_user}' 
                AND date >= date '{date.today() - timedelta(days=days)}'
                GROUP BY type
                ORDER BY type_count DESC
            """
            df = con.execute(query).fetchdf()
            
            # Also get overall totals
            total_query = f"""
                SELECT 
                    COUNT(*) as total_workouts,
                    ROUND(SUM(duration_minutes), 1) as total_minutes,
                    ROUND(SUM(distance_km), 2) as total_distance,
                    ROUND(AVG(duration_minutes), 1) as avg_duration
                FROM workouts
                WHERE user_name = '{current_user}' 
                AND date >= date '{date.today() - timedelta(days=days)}'
            """
            total_df = con.execute(total_query).fetchdf()
            con.close()

            if df.empty or total_df.empty:
                return f"Não há dados de treinos disponíveis para {current_user} nos últimos {days} dias."
            
            total_row = total_df.iloc[0]
            total_workouts = int(total_row.get("total_workouts", 0))
            total_minutes = total_row.get("total_minutes", 0)
            total_distance = total_row.get("total_distance", 0)
            avg_duration = total_row.get("avg_duration", 0)

            if total_workouts == 0:
                return f"Não fizeste nenhum treino nos últimos {days} dias."

            # Build summary
            summary = f"Nos últimos {days} dias fizeste {total_workouts} treino"
            if total_workouts > 1:
                summary += "s"
            
            summary += f", totalizando {total_minutes} minutos de atividade"
            
            if total_distance > 0:
                summary += f" e {total_distance} km percorridos"
            
            summary += f". A duração média dos teus treinos foi de {avg_duration} minutos"
            
            # Add breakdown by type
            if len(df) > 1:
                summary += ". Os tipos de atividade foram: "
                type_details = []
                for _, row in df.iterrows():
                    workout_type = row.get("type", "")
                    count = int(row.get("type_count", 0))
                    type_details.append(f"{count}x {workout_type}")
                summary += ", ".join(type_details)
            elif len(df) == 1:
                workout_type = df.iloc[0].get("type", "")
                summary += f", todos de {workout_type}"
            
            summary += ". Continua assim, estás a manter uma rotina ativa excelente!"

            return summary.strip()

        except Exception as e:
            return f"Não foi possível aceder aos dados de treinos ({str(e)})."

    tool = Tool(
        name="workout_summary",
        description=(
            "Fornece informações detalhadas sobre treinos e atividades físicas "
            "(corrida, ciclismo, natação, caminhada, yoga) incluindo frequência, duração e distâncias. "
            "Usa esta ferramenta quando forem feitas perguntas sobre exercício, fitness, treinos, desporto ou atividade física."
        ),
        func=_get_workout_summary,
    )

    return tool


# --------------------------------------------------------
# Registry of All Tools
# --------------------------------------------------------

def get_all_tools(user_name: str = None) -> list[Tool]:
    """Retorna todas as tools disponíveis para o agent."""
    return [
        create_web_search_tool(),
        create_universal_health_query_tool(user_name), # tool UNIVERSAL para qualquer pergunta específica
        create_health_tool(user_name),                  # tool de saúde abrangente (resumos)
        create_workout_tool(user_name),                 # tool de treinos (resumos)
    ]
