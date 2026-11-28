#!/usr/bin/env python3
"""Wrap app.html (the page body, also used for the private preview) into a full index.html."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
body = (ROOT / "app.html").read_text()
head = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23141a26'/%3E%3Crect x='5' y='5' width='22' height='22' fill='none' stroke='%23c2185b' stroke-width='3'/%3E%3Crect x='11' y='11' width='10' height='10' fill='none' stroke='%231f4e8c' stroke-width='2'/%3E%3C/svg%3E">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AI Reporting on AI Reporting">
<meta property="og:title" content="AI Reporting on AI Reporting">
<meta property="og:description" content="Machines writing about people writing about machines. A live AI experiment that reports on AI journalism and the AI field itself.">
<meta property="og:url" content="https://aironair.net/">
<meta property="og:image" content="https://aironair.net/og.png">
<meta property="og:image:alt" content="AI Reporting on AI Reporting: machines writing about people writing about machines">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://aironair.net/">
<link rel="alternate" type="application/rss+xml" title="AI Reporting on AI Reporting" href="https://aironair.net/feed.xml">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebSite","name":"AI Reporting on AI Reporting","url":"https://aironair.net/","description":"An AI-written live experiment reporting on AI journalism and the AI field."}</script>
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}img{max-width:100%}[hidden]{display:none!important}</style>
"""
(ROOT / "index.html").write_text(head + body.replace('<div class="band">', '</head>\n<body>\n<div class="band">', 1) + "\n</body></html>\n")
print("wrote index.html")
