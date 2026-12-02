using System;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.ComTypes;

public static class STRUXShell
{
    [StructLayout(LayoutKind.Sequential, Pack = 4)]
    private struct PropertyKey
    {
        public Guid Format;
        public int Id;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct PropertyValue
    {
        public ushort Type, Reserved1, Reserved2, Reserved3;
        public IntPtr Pointer, Padding;
    }

    [ComImport, Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IPropertyStore
    {
        void GetCount(out uint count);
        void GetAt(uint index, out PropertyKey key);
        void GetValue(ref PropertyKey key, out PropertyValue value);
        void SetValue(ref PropertyKey key, ref PropertyValue value);
        void Commit();
    }

    [ComImport, Guid("00021401-0000-0000-C000-000000000046")]
    private class ShellLink { }

    [DllImport("shell32.dll")]
    private static extern void SHChangeNotify(int eventId, uint flags, IntPtr first, IntPtr second);

    public static void SetShortcutIdentity(string path, string appId)
    {
        object link = new ShellLink();
        try
        {
            IPersistFile file = (IPersistFile)link;
            file.Load(path, 2);
            IPropertyStore store = (IPropertyStore)link;
            PropertyKey key = new PropertyKey {
                Format = new Guid("9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3"), Id = 5
            };
            PropertyValue value = new PropertyValue { Type = 31, Pointer = Marshal.StringToCoTaskMemUni(appId) };
            try
            {
                store.SetValue(ref key, ref value);
                store.Commit();
                file.Save(path, true);
            }
            finally
            {
                Marshal.FreeCoTaskMem(value.Pointer);
            }
        }
        finally
        {
            Marshal.ReleaseComObject(link);
        }
    }

    public static void RefreshAssociations()
    {
        SHChangeNotify(0x08000000, 0, IntPtr.Zero, IntPtr.Zero);
    }
}
