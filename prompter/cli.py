"""prompter CLI — thin agent-native front-end over PrompterKit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .kit import load_kit


class PrompterError(RuntimeError):
    pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="prompter",
        description="Push/pull Elgato Prompter scripts via Camera Hub on-disk library",
    )
    parser.add_argument("--json", action="store_true", help="Machine-readable output")
    parser.add_argument("--version", action="version", version=f"prompter {__version__}")
    data_parent = argparse.ArgumentParser(add_help=False)
    data_parent.add_argument(
        "--base-dir",
        default=None,
        help="Override Camera Hub data dir (or set PROMPTERKIT_BASE_DIR)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", parents=[data_parent], help="Diagnose Camera Hub library health")
    sub.add_parser("list", parents=[data_parent], help="List registered Prompter scripts")

    p_push = sub.add_parser(
        "push", parents=[data_parent], help="Import a .txt/.md script into Camera Hub"
    )
    p_push.add_argument("file", help="Path to script (.txt or .md)")
    p_push.add_argument("--name", required=True, help="Friendly name shown in Camera Hub")
    p_push.add_argument("--index", type=int, default=0, help="Library order (default: 0 = top)")
    p_push.add_argument(
        "--restart",
        action="store_true",
        help="Stop Camera Hub before write and relaunch after (required for live library)",
    )

    p_pull = sub.add_parser(
        "pull", parents=[data_parent], help="Export a script from Camera Hub to a text file"
    )
    p_pull.add_argument("--name", help="Friendly name")
    p_pull.add_argument("--guid", help="Script GUID")
    p_pull.add_argument("-o", "--output", required=True, help="Output .txt path")

    p_hub = sub.add_parser("hub", help="Camera Hub app lifecycle")
    p_hub.add_argument("action", choices=["status", "start", "stop", "restart"])

    p_show = sub.add_parser(
        "show", parents=[data_parent], help="Print a script's text to stdout"
    )
    p_show.add_argument("--name", help="Friendly name")
    p_show.add_argument("--guid", help="Script GUID")

    args = parser.parse_args(argv)
    try:
        kit = load_kit()
        if args.cmd == "doctor":
            return _cmd_doctor(kit, args)
        if args.cmd == "list":
            return _cmd_list(kit, args)
        if args.cmd == "push":
            return _cmd_push(kit, args)
        if args.cmd == "pull":
            return _cmd_pull(kit, args)
        if args.cmd == "hub":
            return _cmd_hub(kit, args)
        if args.cmd == "show":
            return _cmd_show(kit, args)
        parser.error(f"unknown command {args.cmd}")
        return 2
    except PrompterError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001 — surface kit errors cleanly
        print(f"error: {exc}", file=sys.stderr)
        return 1


def _cmd_doctor(kit, args: argparse.Namespace) -> int:
    rows = kit.diagnose_camerahub(base_dir=args.base_dir)
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    print("prompter doctor")
    print("-" * 72)
    worst = "OK"
    for row in rows:
        status = str(row.get("status", "INFO")).upper()
        label = row.get("check") or row.get("label") or ""
        detail = row.get("detail") or row.get("message") or ""
        # Avoid dumping absolute home paths into agent logs unless useful.
        print(f"{status:<5} {label:<28} {detail}")
        if status == "ERROR":
            worst = "ERROR"
        elif status == "WARN" and worst != "ERROR":
            worst = "WARN"
    return 1 if worst == "ERROR" else 0


def _cmd_list(kit, args: argparse.Namespace) -> int:
    scripts = kit.list_scripts(base_dir=args.base_dir)
    # Sanitize paths in JSON for accidental commits; keep local TTY useful.
    if args.json:
        payload = [
            {
                "guid": s.get("guid"),
                "name": s.get("friendlyName"),
                "index": s.get("index"),
                "missing": s.get("missing"),
            }
            for s in scripts
        ]
        print(json.dumps({"scripts": payload, "count": len(payload)}, indent=2))
        return 0
    if not scripts:
        print("(no scripts)")
        return 0
    for s in scripts:
        mark = " MISSING" if s.get("missing") else ""
        print(f"{s.get('index'):>3}  {s.get('friendlyName')}{mark}")
    return 0


def _cmd_push(kit, args: argparse.Namespace) -> int:
    path = Path(args.file).expanduser()
    if not path.is_file():
        raise PrompterError(f"file not found: {path}")
    name = args.name.strip()
    if not name:
        raise PrompterError("--name must not be empty")

    restarted = False
    if args.restart:
        if kit.camerahub_is_running():
            print("Stopping Camera Hub...")
            kit.camerahub_stop(wait=True)
            restarted = True
    elif kit.camerahub_is_running():
        print(
            "warning: Camera Hub is running; write may be overwritten. Use --restart.",
            file=sys.stderr,
        )

    script_path, settings_path = kit.import_script(
        str(path),
        name,
        args.index,
        base_dir=args.base_dir,
    )
    payload = {
        "name": name,
        "index": args.index,
        "script_path": script_path,
        "settings_path": settings_path,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"pushed {name!r} (index={args.index})")
        print(f"script: {script_path}")

    if restarted:
        print("Starting Camera Hub...")
        kit.camerahub_start()
        print("Camera Hub relaunched — select the script on the Prompter if needed.")
    return 0


def _cmd_pull(kit, args: argparse.Namespace) -> int:
    guid = _resolve_guid(kit, args)
    out = Path(args.output).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    written = kit.export_script(guid, str(out), base_dir=args.base_dir)
    if args.json:
        print(json.dumps({"guid": guid, "output": written}, indent=2))
    else:
        print(written)
    return 0


def _cmd_show(kit, args: argparse.Namespace) -> int:
    import tempfile

    guid = _resolve_guid(kit, args)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as tmp:
        tmp_path = tmp.name
    try:
        kit.export_script(guid, tmp_path, base_dir=args.base_dir)
        text = Path(tmp_path).read_text(encoding="utf-8")
    finally:
        Path(tmp_path).unlink(missing_ok=True)
    if args.json:
        print(json.dumps({"guid": guid, "text": text}, indent=2))
    else:
        sys.stdout.write(text)
        if not text.endswith("\n"):
            sys.stdout.write("\n")
    return 0


def _cmd_hub(kit, args: argparse.Namespace) -> int:
    if args.action == "status":
        running = kit.camerahub_is_running()
        payload = {"running": bool(running)}
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print("running" if running else "stopped")
        return 0 if running else 1
    if args.action == "stop":
        kit.camerahub_stop(wait=True)
        print("stopped")
        return 0
    if args.action == "start":
        kit.camerahub_start()
        print("started")
        return 0
    # restart
    if kit.camerahub_is_running():
        kit.camerahub_stop(wait=True)
    kit.camerahub_start()
    print("restarted")
    return 0


def _resolve_guid(kit, args: argparse.Namespace) -> str:
    if args.guid:
        return args.guid.strip()
    if not args.name:
        raise PrompterError("pass --name or --guid")
    wanted = args.name.strip().lower()
    matches = [
        s
        for s in kit.list_scripts(base_dir=args.base_dir)
        if str(s.get("friendlyName", "")).strip().lower() == wanted
    ]
    if not matches:
        raise PrompterError(f"no script named {args.name!r}")
    if len(matches) > 1:
        raise PrompterError(
            f"duplicate name {args.name!r}; use --guid "
            + ", ".join(m["guid"] for m in matches)
        )
    return matches[0]["guid"]


if __name__ == "__main__":
    raise SystemExit(main())
