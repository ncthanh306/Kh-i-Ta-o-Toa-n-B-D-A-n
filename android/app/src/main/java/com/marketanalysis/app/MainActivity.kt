package com.marketanalysis.app
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
class MainActivity : ComponentActivity() {
override fun onCreate(savedInstanceState: Bundle?) {
super.onCreate(savedInstanceState)
setContent {
var serverIp by remember { mutableStateOf("http://192.168.1.10:8000") }
Surface(modifier = Modifier.fillMaxSize()) {
Column(modifier = Modifier.padding(16.dp)) {
Text("PHÂN TÍCH THỊ TRƯỜNG AI", style = MaterialTheme.typography.headlineSmall)
Spacer(modifier = Modifier.height(12.dp))
OutlinedTextField(
value = serverIp,
onValueChange = { serverIp = it },
label = { Text("Địa chỉ IP Máy Chủ Windows (.EXE)") },
modifier = Modifier.fillMaxWidth()
)
Spacer(modifier = Modifier.height(12.dp))
Text("Trạng thái: Sẵn sàng kết nối nguồn mở (Không cần API Key).")
}
}
}
}
}
