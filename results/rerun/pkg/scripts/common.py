"""Paths shared by the runners: package root, toolkit (for prt.integrity) and the shared probe cache."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit"))
CACHE = os.environ.get("PROBE_CACHE", os.path.join(PKG, "..", "..", "cache", "datasets", "debevec-light-probes"))
sys.path[:0] = [os.path.join(PKG, "src"), TOOLKIT]
