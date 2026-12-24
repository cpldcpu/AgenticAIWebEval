"""The two pictures over water -> gen/dragon.bin, gen/logo.bin"""
import sys, fli, logo
if len(sys.argv) < 2 or sys.argv[1] == 'dragon': fli.convert(fli.reflect(fli.dragon()), 'dragon')
if len(sys.argv) < 2 or sys.argv[1] == 'logo': fli.convert(logo.whole(), 'logo', 1.5, 52)
