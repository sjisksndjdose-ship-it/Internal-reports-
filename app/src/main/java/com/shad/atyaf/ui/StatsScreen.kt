package com.shad.atyaf.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.shad.atyaf.data.LogStore
import com.shad.atyaf.data.ReportLog
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

@Composable
fun StatsScreen() {
    var logs by remember { mutableStateOf(LogStore.list()) }
    var selected by remember { mutableStateOf<ReportLog?>(null) }

    val successCount = logs.count { it.status == "success" }
    val failedCount = logs.count { it.status == "failed" }

    Column(Modifier.fillMaxSize().padding(16.dp)) {
        Text("الإحصائيات", style = MaterialTheme.typography.headlineMedium)
        Spacer(Modifier.height(16.dp))

        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Card(modifier = Modifier.weight(1f)) {
                Column(Modifier.padding(16.dp)) {
                    Text("ناجحة", style = MaterialTheme.typography.labelMedium)
                    Text("$successCount",
                        style = MaterialTheme.typography.headlineMedium,
                        color = Color(0xFF10B981),
                        fontWeight = FontWeight.Bold)
                }
            }
            Card(modifier = Modifier.weight(1f)) {
                Column(Modifier.padding(16.dp)) {
                    Text("فاشلة", style = MaterialTheme.typography.labelMedium)
                    Text("$failedCount",
                        style = MaterialTheme.typography.headlineMedium,
                        color = MaterialTheme.colorScheme.error,
                        fontWeight = FontWeight.Bold)
                }
            }
        }

        Spacer(Modifier.height(16.dp))

        Row(
            verticalAlignment = androidx.compose.ui.Alignment.CenterVertically,
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("السجل", style = MaterialTheme.typography.titleLarge, modifier = Modifier.weight(1f))
            TextButton(onClick = { LogStore.clear(); logs = emptyList() }) { Text("مسح") }
        }

        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(logs) { log ->
                Card(
                    modifier = Modifier.fillMaxWidth().clickable { selected = log }
                ) {
                    Column(Modifier.padding(12.dp)) {
                        Row {
                            Text(log.link, modifier = Modifier.weight(1f), maxLines = 1)
                            Text(
                                if (log.status == "success") "✓" else "✗",
                                color = if (log.status == "success") Color(0xFF10B981) else MaterialTheme.colorScheme.error,
                                fontWeight = FontWeight.Bold
                            )
                        }
                        Text(log.violationLabel, style = MaterialTheme.typography.bodySmall)
                        Text(formatDate(log.timestamp), style = MaterialTheme.typography.labelSmall)
                    }
                }
            }
        }
    }

    selected?.let { log ->
        AlertDialog(
            onDismissRequest = { selected = null },
            title = { Text("تفاصيل البلاغ") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("الرابط: ${log.link}")
                    Text("المخالفة: ${log.violationLabel}")
                    Text("الحالة: ${if (log.status == "success") "ناجح" else "فاشل"}")
                    if (log.reason.isNotBlank()) Text("السبب: ${log.reason}")
                    if (log.template.isNotBlank()) Text("الكليشة: ${log.template}")
                    if (log.error.isNotBlank()) Text("خطأ: ${log.error}", color = MaterialTheme.colorScheme.error)
                    Text("الوقت: ${formatDate(log.timestamp)}", style = MaterialTheme.typography.labelSmall)
                }
            },
            confirmButton = { TextButton(onClick = { selected = null }) { Text("إغلاق") } }
        )
    }
}

private fun formatDate(ts: Long): String =
    SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(Date(ts))
