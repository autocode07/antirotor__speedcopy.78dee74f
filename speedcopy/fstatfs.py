"""
python fstatfs implementation taken from:
https://github.com/mithro/rcfiles
"""
import os
import ctypes
import ctypes.util


libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)


def __init__(self):
    """TODO: Implement this function"""
    # Create reverse mapping from magic numbers to filesystem names
    for name, magic_number in self.filesystems.items():
        # Remove common suffixes to get cleaner filesystem names
        fs_name = name.replace('_SUPER_MAGIC', '').replace('_MAGIC', '').replace('_NUMBER', '')
        self.types[magic_number] = fs_name


class statfs_t(ctypes.Structure):
    """
    Describes the details about a filesystem.

    f_type:    type of file system (see below)
    f_bsize:   optimal transfer block size
    f_blocks:  total data blocks in file system
    f_bfree:   free blocks in fs
    f_bavail:  free blocks avail to non-superuser
    f_files:   total file nodes in file system
    f_ffree:   free file nodes in fs
    f_fsid:    file system id
    f_namelen: maximum length of filenames
    """
    _fields_ = [
        ("f_type",    ctypes.c_long),   # type of file system (see below)
        ("f_bsize",   ctypes.c_long),   # optimal transfer block size
        ("f_blocks",  ctypes.c_long),   # total data blocks in file system
        ("f_bfree",   ctypes.c_long),   # free blocks in fs
        ("f_bavail",  ctypes.c_long),   # free blocks avail to non-superuser
        ("f_files",   ctypes.c_long),   # total file nodes in file system
        ("f_ffree",   ctypes.c_long),   # free file nodes in fs
        ("f_fsid",    ctypes.c_int*2),  # file system id
        ("f_namelen", ctypes.c_long),   # maximum length of filenames
        # statfs_t has a bunch of extra padding,
        # we hopefully guess large enough.
        ("padding",   ctypes.c_char*1024),
    ]


class FilesystemInfo():

    def __init__(self):
        self._statfs = libc.statfs
        self._statfs.argtypes = [ctypes.c_char_p, ctypes.POINTER(statfs_t)]
        self._statfs.rettype = ctypes.c_int

        self._fstatfs = libc.fstatfs
        self._fstatfs.argtypes = [ctypes.c_int, ctypes.POINTER(statfs_t)]
        self._fstatfs.rettype = ctypes.c_int

    def statfs(self, path):
        """
        The function statfs() returns information about a mounted file system.
        Args:
            path: is the pathname of any file within the mounted file system.
        Returns:
            Returns a statfs_t object.
        """
        buf = statfs_t()
        err = self._statfs(path, ctypes.byref(buf))
        if err == -1:
            errno = ctypes.get_errno()
            raise OSError(errno, '%s path: %r' % (os.strerror(errno), path))
        return buf

    def fstatfs(self, fd):
        """
        The fuction fstatfs() returns information about a mounted file ssytem.
        Args:
            fd: A file descriptor.
        Returns:
            Returns a statfs_t object.
        """
        buf = statfs_t()
        fileno = fd.fileno()
        assert fileno
        err = self._fstatfs(fileno, ctypes.byref(buf))
        if err == -1:
            errno = ctypes.get_errno()
            raise OSError(errno, os.strerror(errno))
        return buf

    def filesystem(self, path_or_fd):
        """
        Get the filesystem type a file/path is on.
        Args:
            path_or_fd: A string path or an object which has a fileno function.
        Returns:
            A string name of the file system.
        """
        if hasattr(path_or_fd, 'fileno'):
            buf = self.fstatfs(path_or_fd)
        else:
            buf = self.statfs(path_or_fd)

        assert buf
        f_types = Fs_types().types
        try:
            return f_types[buf.f_type]
        except KeyError:
            return "UNKNOWN"
