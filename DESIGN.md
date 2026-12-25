---
name: Champ Libre Studio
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

A top bar shows the Champ Libre mark and connection state. The workspace pairs a monitor, telemetry and session log with a session form. The CSS supplies responsive layouts.

## Shapes

Controls, panels and status treatments use modest rounded corners and thin borders. Focus-visible uses a two-pixel accent outline.

The Champ Libre mark uses a video frame with an open upper-right corner and a diagonal stroke that extends out of the frame. Broad lime shapes stay legible in the favicon and Studio header. The dark tile and neutral border work against both the README and Studio backgrounds.

## Components

Use labeled native controls and fieldsets for camera, stream mode, network and output. Primary and secondary buttons distinguish start from stop. Preview placeholders, telemetry, live status and expandable logs communicate session state.

## Do's and Don'ts

Keep preview and operational status prominent. Retain accessible labels and visible keyboard focus. Avoid decorative patterns that compete with the feed. Do not copy reference software interfaces.

## Design review

Design Slop Cop flags Studio's dark palette under “Perma dark”. This is a false positive for the video monitor. Dark surfaces surround the feed, and high-contrast text and status accents keep the controls legible.
