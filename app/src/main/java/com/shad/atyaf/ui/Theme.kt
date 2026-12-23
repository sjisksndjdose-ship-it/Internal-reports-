package com.shad.atyaf.ui

import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val Purple = Color(0xFFA855F7)
private val PurpleDark = Color(0xFF7C3AED)
private val PurpleContainer = Color(0xFF4C1D95)
private val PurpleText = Color(0xFFE9D5FF)
private val BlackBg = Color(0xFF0A0612)
private val Surface = Color(0xFF161020)
private val SurfaceVariant = Color(0xFF1F1630)

private val DarkColors = darkColorScheme(
    primary = Purple,
    onPrimary = Color.White,
    primaryContainer = PurpleContainer,
    onPrimaryContainer = PurpleText,
    secondary = PurpleDark,
    onSecondary = Color.White,
    background = BlackBg,
    onBackground = PurpleText,
    surface = Surface,
    onSurface = PurpleText,
    surfaceVariant = SurfaceVariant,
    onSurfaceVariant = Color(0xFFC4B5FD),
    outline = Color(0xFF3B2B54),
    error = Color(0xFFEF4444),
    onError = Color.White,
)

@Composable
fun AtyafTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = DarkColors,
        content = content
    )
}
