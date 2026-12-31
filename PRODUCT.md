# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

People using supported DJI Osmo cameras as webcams or video sources, including operators who need a local preview and virtual camera output. Audience details beyond this are inferred from the product workflow.

## Product Purpose

Champs-Libre Studio provides a local browser interface to discover a camera, configure a session, start video, monitor the incoming feed and stop cleanly.

## Operating Context

Live View prioritizes responsiveness. Experimental RTMP targets Osmo Action 4 and can request up to 1080p, with FFmpeg and local networking. Direct camera Wi-Fi and LAN have different connection requirements. Virtual camera output is optional. The user may need connection and diagnostic feedback while operating other video applications.

## Capabilities and Constraints

Preserve Python and vanilla HTML, CSS and JavaScript, existing API and security mechanisms, camera and network behavior, video pipelines and virtual camera support. Avoid new application runtime dependencies and unnecessary rendering overhead. Persist preferences without storing passwords in the profile; system credential storage is optional.

## Brand Commitments

A professional, lightweight camera control and video production utility. Elgato Camera Hub, OBS Studio and Blackmagic ATEM Software Control are functional references, not designs to reproduce.

## Evidence on Hand

README.md, camlink/studio/ and tests/test_studio.py document the current product. Real-camera validation depends on available hardware.
