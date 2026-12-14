import os
import sys

import pygame


_WALLPAPERS = {"pared_uni_tile.png", "pared_r3_tile.png"}


class AssetsLoader:
    def __init__(self):
        self._source_cache = {}
        self._scaled_cache = {}
        self._failed_cache = set()
        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        self._assets_dir = os.path.join(base_dir, "assets", "escenario")

    def load(self, filename, size=None):
        if size is not None:
            try:
                size = tuple(int(dimension) for dimension in size)
            except (TypeError, ValueError):
                return None
            if len(size) != 2 or any(dimension <= 0 for dimension in size):
                return None

        cache_key = (filename, size)
        if size is not None and cache_key in self._scaled_cache:
            return self._scaled_cache[cache_key]
        if filename in self._failed_cache:
            return None

        image = self._source_cache.get(filename)
        if image is None:
            path = os.path.join(self._assets_dir, filename)
            try:
                image = pygame.image.load(path).convert_alpha()
                if filename not in _WALLPAPERS:
                    self._remove_white_background(image)
                bounds = image.get_bounding_rect()
                if bounds.width == 0 or bounds.height == 0:
                    self._failed_cache.add(filename)
                    return None
                image = image.subsurface(bounds).copy()
            except (OSError, ValueError, pygame.error):
                self._failed_cache.add(filename)
                return None
            self._source_cache[filename] = image

        if size is None or image.get_size() == size:
            return image

        try:
            scaled = pygame.transform.smoothscale(image, size)
        except (ValueError, pygame.error):
            return None
        self._scaled_cache[cache_key] = scaled
        return scaled

    @staticmethod
    def _remove_white_background(image):
        white_pixels = pygame.mask.from_threshold(
            image, (255, 255, 255, 255), (13, 13, 13, 255)
        )
        alpha_mask = white_pixels.to_surface(
            setcolor=(255, 255, 255, 0),
            unsetcolor=(255, 255, 255, 255),
        )
        image.blit(alpha_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)


assets_loader = AssetsLoader()
