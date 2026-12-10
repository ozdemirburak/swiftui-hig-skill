import SwiftUI

// Test fixture for swiftui-hig. Every problem here is planted on purpose; see ../EXPECTED.md.

struct SettingsView: View {
    @State private var notifications = true
    @State private var darkMode = false

    var body: some View {
        VStack(spacing: 22) {
            CustomSwitch(isOn: $notifications, title: "notifications")
            Toggle("Dark Mode", isOn: $darkMode)
            Button {
                deleteAccount()
            } label: {
                Image(systemName: "xmark.bin")
            }
            .frame(width: 28, height: 28)
        }
        .padding(18)
        .preferredColorScheme(darkMode ? .dark : .light)
    }

    private func deleteAccount() {}
}

struct CustomSwitch: View {
    @Binding var isOn: Bool
    let title: String

    var body: some View {
        HStack {
            Text(title).font(.system(size: 15))
            Spacer()
            Capsule()
                .fill(isOn ? Color.green : Color(red: 0.8, green: 0.8, blue: 0.8))
                .frame(width: 50, height: 30)
                .onTapGesture { isOn.toggle() }
        }
    }
}
