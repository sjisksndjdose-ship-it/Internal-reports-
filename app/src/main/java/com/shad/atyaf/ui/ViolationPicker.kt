package com.shad.atyaf.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowForward
import androidx.compose.material.icons.filled.ChevronLeft
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.shad.atyaf.data.VIOLATION_TREE
import com.shad.atyaf.data.ViolationNode

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ViolationPickerDialog(
    onDismiss: () -> Unit,
    onPick: (ViolationNode) -> Unit
) {
    var path by remember { mutableStateOf<List<ViolationNode>>(emptyList()) }
    val currentList: List<ViolationNode> =
        if (path.isEmpty()) VIOLATION_TREE else path.last().children
    val title = if (path.isEmpty()) "نوع المخالفة" else path.last().label

    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = MaterialTheme.colorScheme.surface,
        title = {
            Row(verticalAlignment = Alignment.CenterVertically) {
                if (path.isNotEmpty()) {
                    IconButton(onClick = { path = path.dropLast(1) }) {
                        Icon(Icons.Filled.ChevronLeft, contentDescription = "رجوع")
                    }
                }
                Text(title, style = MaterialTheme.typography.titleLarge)
            }
        },
        text = {
            LazyColumn(modifier = Modifier.heightIn(max = 480.dp)) {
                items(currentList) { node ->
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable {
                                if (node.isLeaf) {
                                    onPick(node)
                                    onDismiss()
                                } else {
                                    path = path + node
                                }
                            }
                            .padding(vertical = 14.dp, horizontal = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Text(
                            node.label,
                            style = MaterialTheme.typography.bodyLarge,
                            modifier = Modifier.weight(1f)
                        )
                        if (!node.isLeaf) {
                            Icon(
                                Icons.Filled.ArrowForward,
                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                    HorizontalDivider(color = MaterialTheme.colorScheme.outline.copy(alpha = 0.3f))
                }
            }
        },
        confirmButton = {}
    )
}
