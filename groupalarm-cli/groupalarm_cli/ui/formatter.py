"""Rich console formatter for CLI output"""

from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
import pandas as pd

from groupalarm_cli.config.constants import UI_COLORS, DEFAULT_PREVIEW_ROWS


console = Console()


def print_header(title: str, subtitle: Optional[str] = None) -> None:
    """Print formatted header"""
    color = f"rgb({UI_COLORS['header'][0]},{UI_COLORS['header'][1]},{UI_COLORS['header'][2]})"
    text = f"[bold {color}]{title}[/bold {color}]"
    if subtitle:
        text += f"\n[dim {color}]{subtitle}[/dim {color}]"
    
    console.print(Panel(text, expand=False, border_style=color))


def print_success(message: str) -> None:
    """Print success message"""
    color = f"rgb({UI_COLORS['success'][0]},{UI_COLORS['success'][1]},{UI_COLORS['success'][2]})"
    console.print(f"[{color}][bold]\u2713[/bold] {message}[/{color}]")


def print_error(message: str) -> None:
    """Print error message"""
    color = f"rgb({UI_COLORS['error'][0]},{UI_COLORS['error'][1]},{UI_COLORS['error'][2]})"
    console.print(f"[{color}][bold]\u2717[/bold] {message}[/{color}]")


def print_warning(message: str) -> None:
    """Print warning message"""
    color = f"rgb({UI_COLORS['warning'][0]},{UI_COLORS['warning'][1]},{UI_COLORS['warning'][2]})"
    console.print(f"[{color}][bold]![/bold] {message}[/{color}]")


def print_info(message: str) -> None:
    """Print info message"""
    color = f"rgb({UI_COLORS['info'][0]},{UI_COLORS['info'][1]},{UI_COLORS['info'][2]})"
    console.print(f"[{color}][bold]i[/bold] {message}[/{color}]")


def dataframe_to_table(
    df: pd.DataFrame,
    title: Optional[str] = None,
    max_rows: int = DEFAULT_PREVIEW_ROWS,
) -> Table:
    """
    Convert pandas DataFrame to Rich Table.
    
    Args:
        df: DataFrame to convert
        title: Optional table title
        max_rows: Maximum rows to display
        
    Returns:
        Rich Table
    """
    table = Table(title=title, expand=True, show_lines=False)
    
    # Add columns
    for col in df.columns:
        table.add_column(str(col), style="cyan")
    
    # Add rows (limited)
    df_display = df.head(max_rows)
    for _, row in df_display.iterrows():
        row_values = [str(val) if val is not None else "" for val in row.values]
        table.add_row(*row_values)
    
    # Show if truncated
    if len(df) > max_rows:
        table.add_row(
            *["..." for _ in df.columns],
            style="dim"
        )
        console.print(f"\n[dim]Showing {max_rows} of {len(df)} rows[/dim]")
    
    return table


def print_dataframe(
    df: pd.DataFrame,
    title: Optional[str] = None,
    max_rows: int = DEFAULT_PREVIEW_ROWS,
) -> None:
    """
    Print formatted DataFrame.
    
    Args:
        df: DataFrame to print
        title: Optional title
        max_rows: Maximum rows to display
    """
    table = dataframe_to_table(df, title=title, max_rows=max_rows)
    console.print(table)


def print_json(data: dict, title: Optional[str] = None) -> None:
    """
    Print formatted JSON.
    
    Args:
        data: Dictionary to print as JSON
        title: Optional title
    """
    import json
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    syntax = Syntax(json_str, "json", theme="monokai", line_numbers=False)
    
    if title:
        console.print(Panel(syntax, title=title, expand=False))
    else:
        console.print(syntax)
