
import { useNavigate } from 'react-router-dom';
import Button from '../Buttons/button';
import Link from '../Link/link';
import './navBar.css'
import { useAuth } from '../../context/AuthContext';
import UserIcon from '../UserIcon/userIcon';

function NavBar({ onSelectSong, onDeleteSong }) {

    const { isLoggedIn, logout } = useAuth();
    const navigate = useNavigate();

    return (
        <div className='main-content'>
            <div className='first-container'>
                <div className='logo'>
                    <img src='apolloicon.ico' alt="App Logo" width={50}></img>
                </div>
                <div><Link text={"GENERATE MUSIC"} href={"/"}></Link></div>
                <div>
                    <Link text={"INFO"} href={"/info"}></Link>
                </div>
            </div>
            <div className='second-container'>
                {isLoggedIn ? (
                    <UserIcon onLogout={logout} onSelectSong={onSelectSong} onDeleteSong={onDeleteSong} />
                ) : (
                    <>
                        <div>
                            <Link text={"SIGN IN"} href={"/sign-in"}></Link>
                        </div>
                        <div>
                            <Button text={"SIGN UP"} onClick={() => {
                                navigate('/sign-up')
                            }}></Button>
                        </div>
                    </>
                )}
            </div>
        </div>
    );
}

export default NavBar;