---
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
runs: 3
---
Audit this SwiftUI code from my iPhone app (deployment target iOS 18) against Apple's Human Interface Guidelines. For each problem, give the line, why it matters, and the fix.

```swift
import SwiftUI

struct ContentView: View {
    @State private var selected = 0
    @State private var showWelcome = false

    var body: some View {
        VStack(spacing: 0) {
            Group {
                switch selected {
                case 0: FeedView()
                case 1: CheckoutView()
                default: SettingsView()
                }
            }
            CustomTabBar(selected: $selected)
        }
        .onAppear { showWelcome = true }
        .alert("Welcome!", isPresented: $showWelcome) {
            Button("OK") {}
        } message: {
            Text("Thanks for downloading our app.")
        }
    }
}

struct CustomTabBar: View {
    @Binding var selected: Int

    var body: some View {
        HStack {
            ForEach(0..<3) { index in
                Button {
                    selected = index
                } label: {
                    Image(systemName: ["house", "cart", "gear"][index])
                        .foregroundColor(selected == index ? Color(red: 0.95, green: 0.35, blue: 0.1) : .gray)
                }
                .frame(width: 30, height: 30)
                .frame(maxWidth: .infinity)
            }
        }
        .frame(width: UIScreen.main.bounds.width, height: 49)
        .background(Color(red: 0.98, green: 0.98, blue: 0.98))
    }
}

struct FeedView: View {
    @State private var items = ["Morning run", "Groceries", "Call Mum"]

    var body: some View {
        NavigationStack {
            List {
                ForEach(items, id: \.self) { item in
                    HStack {
                        Text(item)
                            .font(.system(size: 12, weight: .light))
                            .foregroundColor(Color(red: 0.6, green: 0.6, blue: 0.6))
                        Spacer()
                        Button {
                            items.removeAll { $0 == item }
                        } label: {
                            Image(systemName: "trash")
                        }
                    }
                }
            }
            .navigationTitle("my feed")
            .toolbar {
                Button { } label: { Image(systemName: "plus.circle") }
                Button("Remove All") { items.removeAll() }
            }
        }
    }
}
```
