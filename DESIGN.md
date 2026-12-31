---
name: Champs-Libre Studio
colors:
  background: "#101113"
  surface: "#181a1d"
  surface-raised: "#212429"
  line: "#30343a"
  text: "#f2f4f6"
  muted: "#a4acb5"
  accent: "#c9ef74"
  primary: "#c9ef74"
  warning: "#ffd18b"
  error: "#ffaaa1"
typography:
  body:
    fontFamily: '"Segoe UI", "Helvetica Neue", system-ui, sans-serif'
    fontSize: 14px
    lineHeight: 1.5
  diagnostics:
    fontFamily: '"Cascadia Mono", "SFMono-Regular", Consolas, monospace'
    fontSize: 12px
    lineHeight: 1.7
spacing:
  control-gap: 12px
  workspace-gap: 24px
rounded:
  panel: 12px
---

## Overview

The existing interface is a dark, compact operating surface centered on a video monitor and session configuration. Preserve the utility character and give operational status priority over decoration.

## Colors

Neutral dark surfaces frame the feed. Lime identifies primary actions and live status, amber transitional states, and pale red errors. Status also has text labels.

## Typography

Segoe UI, Helvetica Neue and system sans-serif form the UI stack at 14px/1.5. Cascadia Mono, SFMono-Regular and Consolas support diagnostic data.

## Layout

A top bar shows identity and connection state. The workspace pairs a monitor, telemetry and session log with a session form. The CSS supplies responsive layouts.

## Shapes

Controls, panels and status treatments use modest rounded corners and thin borders. Focus-visible uses a two-pixel accent outline.

## Components

Use labeled native controls and fieldsets for camera, stream mode, network and output. Primary and secondary buttons distinguish start from stop. Preview placeholders, telemetry, live status and expandable logs communicate session state.

## Do's and Don'ts

Keep preview and operational status prominent. Retain accessible labels and visible keyboard focus. Avoid decorative patterns that compete with the feed. Do not copy reference software interfaces.

## Design review

Design Slop Cop flags the dark palette on the Studio preview. The palette is intentional for the video monitor and matches the surrounding controls. Keep the dark surfaces and preserve legibility for text, controls and status.

The Studio follow-up scan returned 7/100 (Low slop). The dark palette was the only flagged pattern and was reviewed as intentional.
