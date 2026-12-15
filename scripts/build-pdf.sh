#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
umask 077
mkdir -p .app-data
clang -fobjc-arc -framework Cocoa -framework PDFKit -framework Vision backend/native/read_pdf.m -o .app-data/read-pdf
mkdir -p backend/samples
swift -module-cache-path "$PWD/.app-data/swift-cache" scripts/build-samples.swift
