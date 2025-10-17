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
# 🕸️ Web Search Tool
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
# ❤️ Health / Lifestyle Tool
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
# 🏃‍♀️ Workout Tool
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
# 🧰 Registry of All Tools
# --------------------------------------------------------

def get_all_tools(user_name: str = None) -> list[Tool]:
    """Retorna todas as tools disponíveis para o agent."""
    return [
        create_web_search_tool(),
        create_health_tool(user_name),     # 👈 tool de saúde abrangente (inclui sono, passos, etc.)
        create_workout_tool(user_name),    # 👈 tool de treinos com suporte a utilizador específico
    ]
