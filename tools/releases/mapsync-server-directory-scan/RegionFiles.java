// SPDX-License-Identifier: GPL-3.0-only
package com.mapsyncer.server;

import java.io.IOException;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.ArrayList;
import java.util.List;

/** The publisher can rename or remove transient files during discovery. */
final class RegionFiles extends SimpleFileVisitor<Path> {
    private final List<Path> files = new ArrayList<>();
    private final boolean first;
    private final Path root;
    RegionFiles(Path root, boolean first) { this.root = root; this.first = first; }

    static List<Path> scan(Path root, boolean first) throws IOException {
        RegionFiles result = new RegionFiles(root, first);
        Files.walkFileTree(root, result);
        return result.files;
    }

    @Override public FileVisitResult visitFile(Path p, BasicFileAttributes attrs) {
        if (attrs.isRegularFile() && p.getFileName().toString().endsWith(".zip")) {
            files.add(p);
            if (first) return FileVisitResult.TERMINATE;
        }
        return FileVisitResult.CONTINUE;
    }

    @Override public FileVisitResult visitFileFailed(Path p, IOException error) throws IOException {
        if (!p.equals(root) && error instanceof NoSuchFileException) return FileVisitResult.CONTINUE;
        throw error;
    }

    @Override public FileVisitResult postVisitDirectory(Path p, IOException error) throws IOException {
        return error == null ? FileVisitResult.CONTINUE : visitFileFailed(p, error);
    }
}
