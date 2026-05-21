"""APEX main entry point.

Boots brain + voice, arms the wake-word and double-clap detectors, and
routes wake events to conversation / music / screensaver modes.

Usage:
    python apex.py                # full system
    python apex.py --once         # one chat turn from stdin, then exit
    python apex.py --brief        # speak the morning brief and exit
    python apex.py --agent finance "What's runway?"   # one-shot agent call
"""
from __future__ import annotations

import argparse
import signal
import sys
import time

from apex.brain import Brain
from apex.clap_detector import DoubleClapDetector
from apex.conversation import Conversation
from apex.morning_brief import speak_brief
from apex.music import MusicServer
from apex.screensaver import MatrixScreensaver
from apex.triggers import TriggerRouter
from apex.utils import get_logger
from apex.voice import Voice
from apex.wake_word import TriggerMode, WakeEvent, WakeWordDetector
from config import settings

log = get_logger("apex")


def _print_banner() -> None:
    print("=" * 60)
    print("  A.P.E.X.  ::  AUTONOMOUS PERSONAL EXECUTIVE EXPERIENCE")
    print(f"  brain: {settings.model}   voice: {settings.voice}")
    print(f"  operator: {settings.user_name}")
    print("=" * 60)


def _check_environment() -> None:
    for problem in settings.validate():
        log.warning(problem)


def _agent_oneshot(agent_name: str, prompt: str) -> int:
    from agents import REGISTRY
    if agent_name not in REGISTRY:
        print(f"Unknown agent: {agent_name}. Available: {', '.join(REGISTRY)}")
        return 2
    agent = REGISTRY[agent_name]()
    brain = Brain()
    response = agent.run(brain, prompt)
    print(f"[{agent.name}] {response}")
    return 0


def _run_full_system() -> int:
    brain = Brain()
    voice = Voice()
    music = MusicServer()
    screensaver = MatrixScreensaver()
    conversation = Conversation(brain, voice)
    router = TriggerRouter(brain, voice, music, screensaver, conversation)

    detector = WakeWordDetector(on_wake=router.handle)
    clapper = DoubleClapDetector(
        on_double_clap=lambda: router.handle(
            WakeEvent(phrase="<clap>", mode=TriggerMode.CHAT_ONLY, transcript="")
        )
    )

    detector.start()
    clapper.start()
    voice.say(f"APEX online. Standing by, {settings.user_name}.")

    def _shutdown(*_args) -> None:
        log.info("Shutting down APEX…")
        detector.stop()
        clapper.stop()
        screensaver.stop()
        music.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _shutdown)

    while True:
        time.sleep(1.0)


def main() -> int:
    parser = argparse.ArgumentParser(description="APEX voice AI")
    parser.add_argument("--once", action="store_true", help="One stdin chat turn, then exit.")
    parser.add_argument("--brief", action="store_true", help="Speak the morning brief and exit.")
    parser.add_argument("--agent", help="Run a one-shot agent call (finance/sales/ops/content/strategy).")
    parser.add_argument("prompt", nargs="?", help="Prompt for --agent.")
    args = parser.parse_args()

    _print_banner()
    _check_environment()

    if args.agent:
        if not args.prompt:
            print("--agent requires a prompt argument.")
            return 2
        return _agent_oneshot(args.agent, args.prompt)

    if args.brief:
        speak_brief(Brain(), Voice())
        return 0

    if args.once:
        brain = Brain()
        voice = Voice()
        try:
            prompt = input("you> ").strip()
        except EOFError:
            return 0
        if prompt:
            voice.say(brain.respond(prompt))
        return 0

    return _run_full_system()


if __name__ == "__main__":
    sys.exit(main())
