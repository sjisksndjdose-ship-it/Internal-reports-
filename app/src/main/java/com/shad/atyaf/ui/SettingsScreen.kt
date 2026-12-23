package com.shad.atyaf.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.shad.atyaf.data.AccountStore
import com.shad.atyaf.data.SettingsStore

@Composable
fun SettingsScreen() {
    var apiId by remember { mutableStateOf(SettingsStore.apiId.toString().takeIf { it != "0" } ?: "") }
    var apiHash by remember { mutableStateOf(SettingsStore.apiHash) }
    var accounts by remember { mutableStateOf(AccountStore.list()) }
    var showAdd by remember { mutableStateOf(false) }

    Column(
        Modifier.fillMaxSize().padding(16.dp)
    ) {
        Text("الإعدادات", style = MaterialTheme.typography.headlineMedium)
        Spacer(Modifier.height(16.dp))

        Text("إعدادات API (my.telegram.org)", style = MaterialTheme.typography.titleMedium)
        Spacer(Modifier.height(8.dp))

        OutlinedTextField(
            value = apiId,
            onValueChange = { apiId = it.filter { c -> c.isDigit() } },
            label = { Text("API ID") },
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(
            value = apiHash,
            onValueChange = { apiHash = it },
            label = { Text("API Hash") },
            modifier = Modifier.fillMaxWidth()
        )
        Spacer(Modifier.height(8.dp))
        Button(onClick = {
            SettingsStore.apiId = apiId.toIntOrNull() ?: 0
            SettingsStore.apiHash = apiHash
        }, modifier = Modifier.fillMaxWidth()) { Text("حفظ") }

        Spacer(Modifier.height(24.dp))
        HorizontalDivider()
        Spacer(Modifier.height(16.dp))

        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("الحسابات", style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f))
            Button(onClick = { showAdd = true }) { Text("إضافة حساب") }
        }

        Spacer(Modifier.height(12.dp))

        if (accounts.isEmpty()) {
            Text("لا توجد حسابات", color = MaterialTheme.colorScheme.onSurfaceVariant)
        } else {
            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(accounts) { acc ->
                    Card {
                        Row(
                            modifier = Modifier.fillMaxWidth().padding(12.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Column(Modifier.weight(1f)) {
                                Text(acc.phone, style = MaterialTheme.typography.titleMedium)
                                if (acc.name.isNotBlank()) {
                                    Text(acc.name, style = MaterialTheme.typography.bodySmall)
                                }
                            }
                            IconButton(onClick = {
                                AccountStore.remove(acc.phone)
                                accounts = AccountStore.list()
                            }) {
                                Icon(Icons.Filled.Delete, contentDescription = "حذف",
                                    tint = MaterialTheme.colorScheme.error)
                            }
                        }
                    }
                }
            }
        }
    }

    if (showAdd) {
        AddAccountFlow(
            onDismiss = { showAdd = false },
            onDone = {
                accounts = AccountStore.list()
                showAdd = false
            }
        )
    }
}
