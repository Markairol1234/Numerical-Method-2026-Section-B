"""Compatibility entry point for the packaged Forth Bridge solver."""

from cube_solver_rev3 import L, MEMBERS, NODES, main, member_type

__all__ = ["NODES", "MEMBERS", "L", "member_type", "main"]


if __name__ == "__main__":
    main()
