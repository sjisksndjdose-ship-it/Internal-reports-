package com.shad.atyaf.ui

import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.BarChart
import androidx.compose.material.icons.filled.Send
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import com.shad.atyaf.data.SettingsStore

private enum class Tab(val label: String, val icon: ImageVector) {
    Send("الإرسال", Icons.Filled.Send),
    Stats("الإحصائيات", Icons.Filled.BarChart),
    Settings("الإعدادات", Icons.Filled.Settings)
}

@Composable
fun AppRoot() {
    var seenWelcome by remember { mutableStateOf(SettingsStore.seenWelcome) }

    if (!seenWelcome) {
        WelcomeScreen(onStart = {
            SettingsStore.seenWelcome = true
            seenWelcome = true
        })
    } else {
        MainScaffold()
    }
}

@Composable
private fun MainScaffold() {
    var currentTab by remember { mutableStateOf(Tab.Send) }

    Scaffold(
        bottomBar = {
            NavigationBar {
                Tab.entries.forEach { tab ->
                    NavigationBarItem(
                        selected = currentTab == tab,
                        onClick = { currentTab = tab },
                        icon = { Icon(tab.icon, contentDescription = tab.label) },
                        label = { Text(tab.label) }
                    )
                }
            }
        }
    ) { padding ->
        Box(Modifier.padding(padding).fillMaxSize()) {
            when (currentTab) {
                Tab.Send -> SendScreen()
                Tab.Stats -> StatsScreen()
                Tab.Settings -> SettingsScreen()
            }
        }
    }
}
