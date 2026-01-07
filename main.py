import argparse
import asyncio

from app.agent.manus import Manus
from app.logger import logger
from app.schema import AgentState


async def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="Run Manus agent with a prompt")
    parser.add_argument(
        "--prompt", type=str, required=False, help="Input prompt for the agent (single-shot mode)"
    )
    parser.add_argument(
        "--interactive", "-i", action="store_true", help="Run in interactive mode (continuous conversation)"
    )
    parser.add_argument(
        "--clear-history", action="store_true", help="Clear conversation history between tasks in interactive mode"
    )
    args = parser.parse_args()

    # Create and initialize Manus agent
    agent = await Manus.create()

    try:
        # Single-shot mode: Execute one prompt and exit
        if args.prompt:
            logger.warning("Processing your request...")
            await agent.run(args.prompt)
            logger.info("Request processing completed.")
            return

        # Interactive mode: Continuous conversation
        logger.info("🚀 OpenManus Interactive Mode")
        logger.info("=" * 50)
        logger.info("输入你的问题，我会帮你完成任务")
        logger.info("输入 'exit', 'quit', 'q' 退出")
        logger.info("输入 'clear' 清除对话历史")
        logger.info("=" * 50)

        while True:
            try:
                # Get user input
                print()  # Add blank line for readability
                prompt = input("👤 You: ").strip()

                # Handle empty input
                if not prompt:
                    logger.warning("⚠️  请输入问题")
                    continue

                # Handle exit commands
                if prompt.lower() in ['exit', 'quit', 'q']:
                    logger.info("👋 再见！")
                    break

                # Handle clear history command
                if prompt.lower() == 'clear':
                    agent.memory.messages.clear()
                    agent.current_step = 0
                    agent.state = AgentState.IDLE
                    logger.info("🧹 对话历史已清除")
                    continue

                # Process the request
                logger.warning(f"🤖 Processing your request...")
                await agent.run(prompt)
                logger.info("✅ Request processing completed.")

                # Reset agent state for next request
                agent.current_step = 0
                agent.state = AgentState.IDLE

                # Optionally clear history between tasks
                if args.clear_history:
                    agent.memory.messages.clear()
                    logger.debug("🧹 History cleared (--clear-history mode)")

            except KeyboardInterrupt:
                print()  # New line after Ctrl+C
                logger.warning("⚠️  操作被中断，输入新问题继续，或输入 'exit' 退出")
                continue

    except KeyboardInterrupt:
        print()  # New line after Ctrl+C
        logger.warning("👋 程序被中断，再见！")
    finally:
        # Ensure agent resources are cleaned up before exiting
        logger.info("🧹 清理资源中...")
        await agent.cleanup()
        logger.info("✨ 清理完成")


if __name__ == "__main__":
    asyncio.run(main())
