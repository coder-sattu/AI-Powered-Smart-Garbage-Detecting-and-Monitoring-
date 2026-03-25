import { useNavigate } from 'react-router-dom';
import { useState, useEffect } from 'react';
import {
    Box,
    Button,
    IconButton,
    InputAdornment,
    Paper,
    TextField,
    Typography,
    Link as MuiLink,
    Snackbar,
    Alert,
    Dialog,
    DialogContent,
    Stack,
    MenuItem,
} from '@mui/material';
import { Visibility, VisibilityOff, MailOutline, LockOutlined, Language, ArrowForward, Email, Password, Pin } from '@mui/icons-material';

function LoginPage() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [userId, setUserId] = useState(null);

    const [error, setError] = useState("");
    const [institution, setInstitution] = useState("");
    const [emailVerified, setEmailVerified] = useState(false);
    const [showEchoHome, setShowEchoHome] = useState(
        localStorage.getItem("showEchoHome") === "true"
    );
    const [showVerificationModal, setShowVerificationModal] = useState(false);
    const [hasStoredInstitution, setHasStoredInstitution] = useState(false);
    const [hasCheckedUser, setHasCheckedUser] = useState(false);
    const [userExists, setUserExists] = useState(false);
    const [verificationEmail, setVerificationEmail] = useState("");
    const [passwordError, setPasswordError] = useState("");
    // New user registration fields
    const [fullName, setFullName] = useState("");
    const [gender, setGender] = useState("");
    const [phone, setPhone] = useState("");
    const [newPassword, setNewPassword] = useState("");
    const [confirmPassword, setConfirmPassword] = useState("");
    const [showPassword, setShowPassword] = useState(false);
    const [showConfirmPassword, setShowConfirmPassword] = useState(false);
    useEffect(() => {
        console.log("Password updated:", password);
    }, [password]);

    const [snackbar, setSnackbar] = useState({
        open: false,
        message: "",
        severity: "info",
    });

    const navigate = useNavigate();

    useEffect(() => {
        const storedInstitution = localStorage.getItem("institution");
        const storedDomain = localStorage.getItem("domain");
        const storedEmail = localStorage.getItem("email");
        const storedIsEmailVerified = localStorage.getItem("isEmailVerified");

        if (storedInstitution && storedDomain) {
            setHasStoredInstitution(true);
            setInstitution(storedInstitution);
        }

        // 🔥 NEW CONDITION
        if (
            storedInstitution &&
            storedDomain &&
            storedEmail &&
            storedIsEmailVerified === "0" // not verified
        ) {
            setEmail(storedEmail);
            setShowEchoHome(true);
        }

    }, []);

    const handleLogin = async () => {
        console.log("Login attempt with:", { email, password: "***" });
        setError(""); // Clear previous errors

        // Simple validation - just check if email and password are entered
        if (!email || !password) {
            setError("Please enter both email and password");
            return;
        }

        // Check if email contains @gmail.com
        if (email.includes("@gmail.com")) {
            // Store login state
            localStorage.setItem("isLoggedIn", "true");
            localStorage.setItem("userEmail", email);
            localStorage.setItem("user", JSON.stringify({
                id: 1,
                name: email.split('@')[0],
                email: email,
                is_email_verified: true,
                yoga_terms_conditions: true,
                package_type: 'basic',
                account_type: 'user',
                account_id: 'acc_001'
            }));
            localStorage.setItem("user_id", "1");
            localStorage.setItem("email", email);
            localStorage.setItem("isEmailVerified", "1");
            localStorage.setItem("user_name", email.split('@')[0]);
            
            console.log("Login successful");
            navigate("/dashboard");
        } else {
            setError("Please use a @gmail.com email address");
        }
    };

    const handleClose = (_, reason) => {
        if (reason === "clickaway") return; // Prevent closing when clicked outside
        setSnackbar((prev) => ({ ...prev, open: false }));
    };

    const handleInstitutionContinue = async () => {
        setError("");
        
        // Simple validation - just check if institution is entered
        if (institution && institution.trim()) {
            const institutionValue = institution.trim();
            const domainValue = 'gmail.com'; // Default to gmail.com

            localStorage.setItem("institution", institutionValue);
            localStorage.setItem("domain", domainValue);
            setHasStoredInstitution(true);
            setInstitution(institutionValue);
        } else {
            setSnackbar({
                open: true,
                message: "Please enter an institution name",
                severity: "error"
            });
        }
    };

    const buildFinalEmail = () => {
        const cachedDomain = localStorage.getItem("domain");
        let finalEmail = email.trim();

        if (!finalEmail.includes("@")) {
            if (!cachedDomain) return null;
            finalEmail = `${finalEmail}@${cachedDomain}`;
        }

        return finalEmail;
    };

    const handleSendVerification = async () => {
        const finalEmail = buildFinalEmail();

        if (!finalEmail) {
            setError("Domain missing. Please reselect institution.");
            return;
        }

        // Simple validation - just check if password is entered
        if (!password) {
            setPasswordError("Please enter password");
            setShowEchoHome(false);
            return;
        }

        // Clear error if success
        setPasswordError("");

        if (finalEmail) {
            localStorage.setItem("email", finalEmail);
        }

        if (finalEmail) {
            localStorage.setItem("institution", institution);
            localStorage.setItem("domain", "gmail.com");
            localStorage.setItem("isEmailVerified", "1");
            setEmailVerified(true);
        }

        setVerificationEmail(finalEmail);

        if (userExists === true) {
            setShowVerificationModal(false);
            setShowEchoHome(true);
            localStorage.setItem("showEchoHome", "true");
        } else {
            setShowVerificationModal(true);
        }
    };

    const handleCheckUser = async () => {
        try {
            const finalEmail = buildFinalEmail();

            if (!finalEmail) {
                setError("Domain missing. Please reselect institution.");
                return;
            }

            // Simple check - user exists if email contains @gmail.com
            const userData = {
                id: 1,
                name: finalEmail.split('@')[0],
                email: finalEmail,
                exists: finalEmail.includes('@gmail.com')
            };

            console.log("User check result:", userData);
            setUserId(userData?.id);

            localStorage.setItem("email", finalEmail);

            setHasCheckedUser(true);
            setUserExists(!!userData?.exists);

        } catch (error) {
            console.error("User check failed:", error);
            setHasCheckedUser(true);
            setUserExists(false);
        }
    };

    const handleRegistration = async () => {
        try {
            setError("");

            // Validation
            if (!fullName || !gender || !phone || !newPassword || !confirmPassword) {
                setError("All fields are required");
                return;
            }

            if (newPassword !== confirmPassword) {
                setError("Passwords do not match");
                return;
            }

            if (newPassword.length < 6) {
                setError("Password must be at least 6 characters long");
                return;
            }

            const finalEmail = buildFinalEmail();
            if (!finalEmail) {
                setError("Domain missing. Please reselect institution.");
                return;
            }

            const userData = {
                loginText: institution,
                email: finalEmail,
                fullName: fullName,
                gender: gender,
                phone: phone,
                password: newPassword,
            };

            console.log("Registration data:", userData);

            // Simple success response
            const result = {
                success: true,
                data: {
                    id: Date.now(),
                    name: userData.fullName,
                    email: userData.email,
                    gender: userData.gender,
                    phone: userData.phone
                }
            };

            console.log("Registration result:", result);

            if (result.success) {
                const newUserId = result.data.id;

                // ✅ store userId immediately
                setUserId(newUserId);

                // Reset form
                setFullName("");
                setGender("");
                setPhone("");
                setNewPassword("");
                setConfirmPassword("");

                setShowVerificationModal(true);

            } else {
                setError(result.error || "Registration failed");
            }
        } catch (error) {
            console.error("Registration error:", error);
            setError("Network error. Please try again.");
        }
    };

    return (

        <Box sx={{
            minHeight: '100vh',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            // background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            background: 'linear-gradient(135deg, #f8fffe 0%, #f5f3ff 100%)',
            p: 2,
            position: 'relative',
            overflow: 'hidden'
        }}>
            {/* 🔥 Top Left Branding */}
           



            <Box
                sx={{
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    width: '100%',
                    height: '100%',
                    pointerEvents: 'none',
                    zIndex: 0,
                }}
            >
                <Box
                    sx={{
                        position: 'absolute',
                        width: 400,
                        height: 400,
                        borderRadius: '50%',
                        top: -100,
                        right: -100,
                        background: 'linear-gradient(135deg, #2ECC71, #1ABC9C)',
                        opacity: 0.1,
                        animation: 'float 20s infinite ease-in-out',
                        animationDelay: '0s',
                    }}
                />
                <Box
                    sx={{
                        position: 'absolute',
                        width: 300,
                        height: 300,
                        borderRadius: '50%',
                        bottom: -50,
                        left: -50,
                        background: 'linear-gradient(135deg, #1ABC9C, #9B59B6)',
                        opacity: 0.1,
                        animation: 'float 20s infinite ease-in-out',
                        animationDelay: '-5s',
                    }}
                />
                <Box
                    sx={{
                        position: 'absolute',
                        width: 200,
                        height: 200,
                        borderRadius: '50%',
                        top: '50%',
                        left: '10%',
                        background: 'linear-gradient(135deg, #9B59B6, #A855F7)',
                        opacity: 0.1,
                        animation: 'float 20s infinite ease-in-out',
                        animationDelay: '-10s',
                    }}
                />
            </Box>

            {/* Left Side Content */}
            {/* <Box sx={{
                display: { xs: 'none', md: 'flex' },
                flexDirection: 'column',
                color: 'white',
                maxWidth: '50%',
                p: 4,
                zIndex: 1
            }}>
                <Typography
                    sx={{
                        mt: 1,
                        fontSize: 26,
                        fontWeight: 700,
                        background: 'linear-gradient(135deg, #22c55e, #14b8a6, #8b5cf6)',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                        backgroundClip: 'text',
                        display: 'inline-block',
                        lineHeight: 1.3,
                    }}
                >
                    Shine. Thrive. Succeed.
                </Typography>
                <Typography
                    sx={{
                        mt: 2.5,
                        maxWidth: 560,
                        lineHeight: 1.7,
                        fontWeight: 500,
                        background: 'linear-gradient(135deg, #22c55e, #14b8a6, #8b5cf6)',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                        backgroundClip: 'text',
                        display: 'inline-block',
                    }}
                >
                    Streamline your care journey with our AI-powered mental wellness platform.
                </Typography>
                <Box sx={{ display: 'flex', mt: 5 }}>
                    <Box sx={{ textAlign: 'center', mr: 4 }}>
                        <img
                            src="/iso.svg"
                            alt="ISO Certified"
                            style={{ height: 60, width: 70, filter: 'hue-rotate(90deg) saturate(1.2) brightness(1.1)' }}
                        />
                        <Typography sx={{ mt: 1, fontSize: 12, fontWeight: 500, opacity: 0.8, color: '#777', }}>
                            ISO 27001<br />Certified
                        </Typography>
                    </Box>
                    <Box sx={{ textAlign: 'center', mr: 2 }}>
                        <img src="/wfmh.svg" alt="WFMH Member" style={{ height: 60 }} />
                        <Typography sx={{ mt: 1, fontSize: 12, fontWeight: 500, opacity: 0.8, color: '#777', }}>
                            WFMH<br />Member
                        </Typography>
                    </Box>
                    <Box sx={{ textAlign: 'center', }}>
                        <img
                            src="/hipaa.svg"
                            alt="HIPAA Compliant"
                            style={{ height: 50, filter: 'hue-rotate(90deg) saturate(1.2) brightness(1.1)' }}
                        />
                        <Typography sx={{ mt: 1, fontSize: 12, fontWeight: 500, opacity: 0.8, color: '#777', }}>
                            HIPAA<br />Compliant
                        </Typography>
                    </Box>
                </Box>
            </Box> */}



            {/* Login Form */}
            <Paper
                elevation={24}
                sx={{
                    width: '100%',
                    maxWidth: 520,
                    borderRadius: 4,
                    px: { xs: 3, md: 4 },
                    py: { xs: 3, md: 4 },
                    bgcolor: 'rgba(255, 255, 255, 0.95)',
                    backdropFilter: 'blur(20px)',
                    border: '1px solid rgba(0,0,0,0.05)',
                    boxShadow: '0 24px 40px rgba(0, 0, 0, 0.12)',
                    zIndex: 1,
                    margin: { xs: '0 16px', md: '0 32px' }
                }}
            >
                <Box
                    component="form"
                    sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}

                >
                    <Box sx={{ textAlign: 'center', mb: 2 }}>
                        <Typography
                            sx={{
                                fontSize: { xs: 26, md: 30 },
                                fontWeight: 800,
                                background: 'linear-gradient(135deg, #22c55e, #14b8a6, #8b5cf6)',
                                WebkitBackgroundClip: 'text',
                                WebkitTextFillColor: 'transparent',
                                backgroundClip: 'text',
                            }}
                        >
                            Welcome to Swachh Vision
                        </Typography>
                        <Typography sx={{ color: '#64748B', fontSize: 14, mb: 1 }}>
                            Enter your email & password to get started
                        </Typography>
                    </Box>

                    <TextField
                        label="Email Address"
                        variant="outlined"
                        fullWidth
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        InputProps={{
                            startAdornment: (
                                <InputAdornment position="start">
                                    <MailOutline />
                                </InputAdornment>
                            )
                        }}
                        onKeyDown={(e) => {
                            if (e.key === 'Enter' && email && password) {
                                e.preventDefault();
                                handleLogin();
                            }
                        }}
                    />

                    <TextField
                        label="Password"
                        type={showPassword ? "text" : "password"}
                        variant="outlined"
                        fullWidth
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        sx={{ mt: 2 }}
                        InputProps={{
                            endAdornment: (
                                <InputAdornment position="end">
                                    <IconButton
                                        onClick={() => setShowPassword(!showPassword)}
                                        edge="end"
                                    >
                                        {showPassword ? <VisibilityOff /> : <Visibility />}
                                    </IconButton>
                                </InputAdornment>
                            ),
                        }}
                        onKeyDown={(e) => {
                            if (e.key === 'Enter' && email && password) {
                                e.preventDefault();
                                handleLogin();
                            }
                        }}
                    />

                    {error && (
                        <Typography variant="body2" sx={{ color: 'red', textAlign: 'center', mt: 2 }}>
                            {error}
                        </Typography>
                    )}

                    <Button
                        variant="contained"
                        fullWidth
                        disabled={!email || !password}
                        onClick={handleLogin}
                        sx={{
                            borderRadius: 2,
                            height: 48,
                            background: 'linear-gradient(135deg, #22c55e, #14b8a6, #8b5cf6)',
                            color: '#ffffff',
                            fontSize: 16,
                            fontWeight: 700,
                            textTransform: 'none',
                            boxShadow: '0 8px 20px rgba(34,197,94,0.35)',
                            mt: 2
                        }}
                    >
                        Sign In
                        <ArrowForward sx={{ ml: 1, fontSize: 18 }} />
                    </Button>

                    <Box sx={{ mt: 2, textAlign: 'center' }}>
                       
                    </Box>

                    {/* <Box sx={{ mt: 1, textAlign: 'center' }}>
                        <Typography sx={{ color: '#94A3B8', fontSize: 12 }}>
                            🛡️ Secured by <strong style={{ color: '#64748B' }}>Government of India</strong>
                        </Typography>
                    </Box> */}
                </Box>
            </Paper>

            {/* Email verification dialog */}
            {/* <Dialog
                open={showVerificationModal}
                onClose={() => setShowVerificationModal(false)}
                maxWidth="xs"
                fullWidth
                BackdropProps={{
                    sx: {
                        backgroundColor: 'rgba(0, 0, 0, 0.7)',
                        backdropFilter: 'blur(8px)',
                    }
                }}
                PaperProps={{
                    sx: {
                        borderRadius: 4,
                        p: 3,
                        boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
                    }
                }}
            >
                <DialogContent sx={{ p: 0 }}>
                    <Box sx={{ textAlign: 'center', mb: 4 }}>
                        <Typography
                            sx={{
                                fontSize: 20,
                                fontWeight: 700,
                                background: 'linear-gradient(135deg, #22c55e, #14b8a6, #8b5cf6)',
                                WebkitBackgroundClip: 'text',
                                WebkitTextFillColor: 'transparent',
                                backgroundClip: 'text',
                            }}
                        >
                            Email Verification
                        </Typography>
                        <Typography
                            sx={{
                                fontSize: 13,
                                color: '#64748B',
                                mt: 1
                            }}
                        >
                            We've sent a verification link to your email. Please verify your email address to access all features.
                        </Typography>
                    </Box>
                    <Stack spacing={2}>
                        <Button
                            fullWidth
                            variant="contained"
                            onClick={() => {
                                setShowVerificationModal(false);
                                setShowEchoHome(true);
                                localStorage.setItem("showEchoHome", "true");
                            }}
                            sx={{
                                py: 1.5,
                                borderRadius: 2,
                                textTransform: "none",
                                fontWeight: 600,
                                background: 'linear-gradient(135deg, #22c55e, #14b8a6, #8b5cf6)',
                                color: '#ffffff',
                                '&:hover': {
                                    background: 'linear-gradient(135deg, #16a34a, #0d9488, #7c3aed)',
                                }
                            }}
                        >
                            Proceed to Login
                        </Button>
                    </Stack>
                </DialogContent>
            </Dialog> */}

            {/* <Snackbar
                open={snackbar.open}
                autoHideDuration={3000}
                onClose={handleClose}
                anchorOrigin={{ vertical: "top", horizontal: "right" }}
            >
                <Alert onClose={handleClose} severity={snackbar.severity} sx={{ width: "100%" }}>
                    {snackbar.message}
                </Alert>
            </Snackbar> */}

            {/* <Box
                sx={{
                    position: 'absolute',
                    bottom: 12,
                    left: '50%',
                    transform: 'translateX(-50%)',
                    textAlign: 'center',
                    zIndex: 1,
                }}
            >
                <Typography
                    variant="body2"
                    sx={{
                        fontSize: 12,
                        fontWeight: 600,
                        letterSpacing: '0.3px',
                        background: 'linear-gradient(135deg, #22c55e, #14b8a6, #8b5cf6)',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                        backgroundClip: 'text',
                        display: 'inline-block',
                        lineHeight: 1.4,
                    }}
                >
                    © 2026 Government of India. All rights reserved.
                </Typography>
            </Box> */}

        </Box>
    );
}
export default LoginPage;
