from django.core.management.base import BaseCommand
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.live import Live
from rich.markdown import Markdown
from chatbot.services.llm import LLMService

console = Console()

class Command(BaseCommand):

    help = "Start the Multi-LLM terminal chatbot"

    def add_arguments(self, parser):
        parser.add_argument(
            "--provider",
            choices=["gemini", "groq"],
            default=None,
        )

    def select_provider(self):
        console.print("\n[1] Google Gemini")
        console.print("[2] Groq")

        choice = Prompt.ask("\nSelect provider",
            choices=["1", "2"],
            default="1",
        )

        return {
            "1": "gemini",
            "2": "groq",
        }[choice]

    def handle(self, *args, **options):
        console.clear()

        console.print(
            Panel.fit(
                "[bold cyan]MULTI-LLM[/bold cyan]\n"
                "Terminal AI Assistant",
                border_style="cyan",
            )
        )

        provider = options["provider"] or self.select_provider()

        try:
            service = LLMService(provider)
        except ValueError as error:
            console.print(f"[red]{error}[/red]")
            return

        messages = []

        console.print(f"\n[green]Selected:[/green] {service.model}")
        console.print("[dim]/clear | /model | /exit[/dim]\n")

        try:
            while True:
                user_input = Prompt.ask("[bold cyan]You[/bold cyan]").strip()

                if not user_input:
                    continue

                if user_input == "/exit":
                    break

                if user_input == "/clear":
                    messages.clear()
                    console.print("[yellow]Conversation cleared.[/yellow]")
                    continue

                if user_input == "/model":
                    try:
                        new_provider = self.select_provider()
                        service = LLMService(new_provider)

                        console.print(
                            f"[green]Selected:[/green] {service.model}"
                        )
                    except ValueError as error:
                        console.print(f"[red]{error}[/red]")

                    continue

                messages.append({
                    "role": "user",
                    "content": user_input,
                })

                answer = ""

                try:
                    console.print("\n[bold green]AI[/bold green]")

                    with Live(
                        Markdown(""),
                        console=console,
                        refresh_per_second=10,
                    ) as live:

                        for chunk in service.chat(messages):
                            answer += chunk
                            live.update(Markdown(answer))

                    messages.append({
                        "role": "assistant",
                        "content": answer,
                    })

                    console.print()

                except Exception as error:
                    messages.pop()
                    console.print(
                        f"[red]Request failed: "
                        f"{type(error).__name__}[/red]"
                    )

        except (KeyboardInterrupt, EOFError):
            pass

        finally:
            console.print("\n[cyan]Session finished.[/cyan]")
