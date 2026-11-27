import 'package:flutter/material.dart';
import 'app_colors.dart';

class AppTheme {
  // Poppins uygulamayla birlikte gelir (assets/fonts, SIL OFL 1.1); çalışırken internetten indirilmez
  static ThemeData darkTheme = ThemeData(
    scaffoldBackgroundColor: AppColors.darkNavy,
    brightness: Brightness.dark,
    fontFamily: 'Poppins',
    colorScheme: ColorScheme.fromSeed(
      seedColor: AppColors.yellow,
      brightness: Brightness.dark,
    ),
  );
}
